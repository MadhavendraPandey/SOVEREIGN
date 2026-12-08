import os
from dataclasses import dataclass, field
from pathlib import Path

MAX_BODY = 2 * 1024 * 1024


@dataclass(frozen=True)
class Settings:
    database: Path = field(default_factory=lambda: Path(".runtime/sovereign.sqlite3"))
    port: int = 8765
    model_registry: Path | None = None
    ollama_endpoint: str = "127.0.0.1:11434"

    def __post_init__(self):
        if not 1024 <= self.port <= 65535:
            raise ValueError("SOVEREIGN_PORT must be between 1024 and 65535.")

    @property
    def host(self):
        return f"127.0.0.1:{self.port}"

    @property
    def origin(self):
        return f"http://{self.host}"

    @classmethod
    def load(cls):
        return cls(Path(os.environ.get("SOVEREIGN_DB", ".runtime/sovereign.sqlite3")),
                   int(os.environ.get("SOVEREIGN_PORT", "8765")),
                   os.environ.get("SOVEREIGN_MODEL_REGISTRY"),
                   os.environ.get("SOVEREIGN_OLLAMA_ENDPOINT", "127.0.0.1:11434"))
