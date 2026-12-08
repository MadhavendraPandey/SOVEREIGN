import http.client
import json
import re
import socket
import time
import tomllib
from contextlib import nullcontext
from dataclasses import dataclass
from pathlib import Path

from .errors import Problem, missing

LOCAL = re.compile(r"(?:http://)?127\.0\.0\.1:([0-9]{1,5})")
TAG = re.compile(r"[a-z0-9][a-z0-9._-]{0,62}:[a-z0-9][a-z0-9._-]{0,62}")
HEX = re.compile(r"[a-f0-9]{64}")
MODEL_ID = re.compile(r"[a-z0-9][a-z0-9-]{0,47}")


@dataclass(frozen=True)
class Model:
    id: str
    tag: str
    digest: str
    role: str
    context: int = 2048
    output: int = 224
    dimensions: int = 768

    def __post_init__(self):
        if (
            not MODEL_ID.fullmatch(self.id) or not TAG.fullmatch(self.tag)
            or "cloud" in self.tag or not HEX.fullmatch(self.digest)
            or self.role not in {"chat", "embedding"}
            or type(self.context) is not int or not 2048 <= self.context <= 4096
            or type(self.output) is not int or not 64 <= self.output <= 256
            or type(self.dimensions) is not int or not 1 <= self.dimensions <= 2048
        ):
            raise ValueError("Invalid model registry entry.")


class Registry:
    def __init__(self, entries=(), default=None, embedding=None):
        models = {model.id: model for model in entries}
        if len(models) != len(entries):
            raise ValueError("Duplicate model registry ID.")
        for key, role in ((default, "chat"), (embedding, "embedding")):
            if key is not None and (key not in models or models[key].role != role):
                raise ValueError("Wrong role for registry default.")
        self.models = models
        self.default = default
        self.embedding = models.get(embedding)

    @classmethod
    def load(cls, path):
        if not path:
            return cls()
        with Path(path).open("rb") as file:
            data = tomllib.load(file)
        return cls([Model(**entry) for entry in data["models"]], data.get("default_chat"),
                   data.get("embedding"))

    def chat(self, model_id=None, digest=None):
        model = self.models.get(model_id or self.default)
        if model and model.role == "chat" and digest in (None, model.digest):
            return model
        if not self.default and model_id is None:
            raise Problem(503, "model_unconfigured", "A local chat model has not been configured.")
        raise missing()


def unavailable():
    return Problem(503, "model_unavailable", "The selected local model is unavailable.")


def bad_model():
    return Problem(502, "invalid_model_response", "Local inference returned an invalid response.")


class Ollama:
    def __init__(self, endpoint):
        match = LOCAL.fullmatch(endpoint)
        if not match or not 1 <= int(match[1]) <= 65535:
            raise ValueError("Ollama must use literal IPv4 loopback and an explicit port.")
        self.port = int(match[1])

    def records(self, method, path, payload, *, stream, deadline, authorize=None):
        def remaining():
            seconds = deadline - time.monotonic()
            if seconds <= 0:
                raise TimeoutError()
            return seconds

        connection = http.client.HTTPConnection("127.0.0.1", self.port)
        try:
            connection.timeout = remaining()
            connection.connect()
            network = connection.sock
            body = None if payload is None else json.dumps(payload, ensure_ascii=True).encode("ascii")
            with authorize() if authorize else nullcontext():
                network.settimeout(min(remaining(), 2))
                connection.request(method, path, body=body,
                                   headers={"Content-Type": "application/json", "Accept-Encoding": "identity"})
            network.settimeout(remaining())
            response = connection.getresponse()
            if response.status != 200:
                raise unavailable()
            with response:
                for _ in range(2048):
                    network.settimeout(remaining())
                    line = response.readline(32769) if stream else response.read(1048577)
                    if not line:
                        return
                    if len(line) > (32768 if stream else 1048576):
                        raise bad_model()
                    row = json.loads(line)
                    if not isinstance(row, dict) or "error" in row:
                        raise bad_model()
                    yield row
                    if not stream:
                        return
                raise bad_model()
        except (socket.timeout, TimeoutError):
            raise Problem(504, "model_timeout", "Local inference exceeded the time limit.") from None
        except (ValueError, RecursionError):
            raise bad_model() from None
        except (OSError, http.client.HTTPException):
            raise unavailable() from None
        finally:
            connection.close()

    def json(self, method, path, payload, deadline, authorize=None):
        with_records = self.records(method, path, payload, stream=False, deadline=deadline, authorize=authorize)
        try:
            return next(with_records, None) or {}
        finally:
            with_records.close()

    def check(self, model, deadline):
        def models(path):
            rows = self.json("GET", path, None, min(deadline, time.monotonic() + 5)).get("models")
            if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
                raise bad_model()
            return rows

        installed = next((row for row in models("/api/tags") if row.get("name") == model.tag), None)
        if (not installed or installed.get("digest") != model.digest or
                installed.get("remote_model") or installed.get("remote_host")):
            raise Problem(503, "model_identity", "Local model identity could not be verified.")
        active = models("/api/ps")
        if any(row.get("digest") != model.digest for row in active):
            raise Problem(503, "model_busy", "Another model is already resident in the local runtime.")
        # Release project-triggered loads. Preserve the residency of a model already in use.
        return {} if active else {"keep_alive": 0}

    def embed(self, model, texts, deadline, authorize=None):
        residency = self.check(model, deadline)
        response = self.json("POST", "/api/embed", {
            "model": model.tag, "input": texts, "truncate": False, "dimensions": model.dimensions,
            "options": {"num_ctx": model.context}, **residency,
        }, deadline, authorize=authorize)
        vectors = response.get("embeddings")
        if not isinstance(vectors, list) or len(vectors) != len(texts):
            raise bad_model()
        return vectors

    def chat(self, model, messages, schema, deadline, authorize):
        residency = self.check(model, deadline)
        return self.records("POST", "/api/chat", {
            "model": model.tag, "messages": messages, "stream": True, "think": False,
            "format": schema, "options": {"num_ctx": model.context, "num_predict": model.output,
                                          "temperature": 0, "seed": 19}, **residency,
        }, stream=True, deadline=deadline, authorize=authorize)
