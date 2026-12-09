"""Offline verification of pinned application wheels and project-owned Ollama model copies."""
import argparse
import hashlib
import json
import re
import sys
from importlib import metadata
from pathlib import Path
from zipfile import ZipFile

from .ollama import HEX, Registry

LOCK_ENTRY = re.compile(r"([a-z0-9_]+)==([\w.]+) --hash=sha256:([0-9a-f]{64})")


def file_hash(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify_wheels(directory, lock):
    results = []
    for line in lock.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        match = LOCK_ENTRY.fullmatch(line)
        if not match:
            raise ValueError("Unsupported wheel lock entry.")
        name, version, expected = match.groups()
        paths = list(directory.glob(f"{name}-{version}-*.whl"))
        if len(paths) != 1 or file_hash(paths[0]) != expected:
            raise ValueError(f"Wheel digest or selection mismatch for {name}.")
        dist = metadata.distribution(name)
        if dist.version != version:
            raise ValueError(f"Installed version mismatch for {name}.")
        checked = 0
        notices = []
        with ZipFile(paths[0]) as wheel:
            for entry in wheel.namelist():
                if entry.endswith("/") or entry.endswith(".dist-info/RECORD"):
                    continue
                if dist.locate_file(entry).read_bytes() != wheel.read(entry):
                    raise ValueError(f"Installed wheel member differs for {name}/{entry}.")
                checked += 1
                if any(word in entry.lower() for word in ("license", "copying", "notice")):
                    notices.append(entry)
        results.append(dict(package=name, version=version, sha256=expected, members=checked, notices=notices))
    if not results:
        raise ValueError("The wheel lock is empty.")
    return results


def inside(root, path):
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(root):
        raise ValueError("Model artifact outside the selected store.")
    return resolved


def verify_models(directory, registry):
    root = directory.resolve(strict=True)
    results = []
    for model in registry.models.values():
        name, tag = model.tag.split(":")
        path = inside(root, root / "manifests" / "registry.ollama.ai" / "library" / name / tag)
        if path.stat().st_size > 1048576:
            raise ValueError("Oversized model manifest.")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != model.digest:
            raise ValueError(f"Manifest digest mismatch for {model.id}.")
        manifest = json.loads(raw)
        if manifest.get("schemaVersion") != 2 or not isinstance(manifest.get("layers"), list):
            raise ValueError("Unsupported model manifest.")
        descriptors = [manifest["config"], *manifest["layers"]]
        total = 0
        for layer in descriptors:
            digest, size = layer["digest"], layer["size"]
            if (not isinstance(digest, str) or not digest.startswith("sha256:")
                    or not HEX.fullmatch(digest[7:]) or type(size) is not int or size < 0):
                raise ValueError("Invalid content descriptor.")
            blob = inside(root, root / "blobs" / digest.replace(":", "-"))
            if blob.stat().st_size != size or file_hash(blob) != digest[7:]:
                raise ValueError(f"Model blob verification failed for {model.id}.")
            total += size
        results.append(dict(model=model.id, manifest=model.digest, blobs=len(descriptors), bytes=total))
    if not results:
        raise ValueError("The model registry is empty.")
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    wheels = commands.add_parser("wheels")
    wheels.add_argument("directory", type=Path)
    target = "windows" if sys.platform == "win32" else "linux"
    wheels.add_argument("--lock", type=Path, default=Path(f"docs/architecture/{target}-cp313.lock"))
    models = commands.add_parser("models")
    models.add_argument("directory", type=Path)
    models.add_argument("--registry", default="docs/architecture/models.example.toml")
    args = parser.parse_args()
    try:
        if args.command == "wheels":
            result = verify_wheels(args.directory, args.lock)
        else:
            result = verify_models(args.directory, Registry.load(args.registry))
    except (ValueError, KeyError, OSError, metadata.PackageNotFoundError) as error:
        parser.exit(1, f"Integrity check failed: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
