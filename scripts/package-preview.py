"""Build a history-free source candidate from a committed tree."""

import argparse
from io import BytesIO
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import subprocess
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


PREVIEW = "docs/screenshots/preview/"
SCREENSHOTS = "docs/screenshots/"
PUBLIC_SITE_MEDIA = {
    "site/media/industrial.webp", "site/media/aerospace.webp", "site/media/archive.webp",
    "site/media/walkthrough.webp", "site/media/walkthrough.webm",
}
OMITTED_SUFFIXES = {".gif", ".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm", ".mov"}
PRIVATE_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".log", ".pem", ".key", ".pfx", ".gguf", ".safetensors", ".whl"}
PRIVATE_DIRS = {".git", ".runtime", ".venv", "wheelhouse", "backups", "__pycache__"}
MARKDOWN_LINK = re.compile(r"!?\[([^\]\n]*)\]\(([^)\n]+)\)")
REQUIRED = {
    "README.md", "INSTALLATION.md", "QUICKSTART.md", "LICENSE", "NOTICE", "CHANGELOG.md",
    "THIRD_PARTY_NOTICES.md", "SECURITY.md", "CONTRIBUTING.md", ".gitignore",
    ".github/workflows/ci.yml", "sovereign/__init__.py", "tests/test_routes.py",
    *(PREVIEW + file + ".png" for file in ("operations", "sign-in", "knowledge-graph", "reports")),
    *PUBLIC_SITE_MEDIA,
}


def rewrite_links(name, content, exists, omitted_media):
    def process(match):
        label, location = match.groups()
        link = urlsplit(location.strip("<>"))
        if link.scheme or link.netloc or not link.path:
            return match[0]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(name), unquote(link.path)))
        if target in exists:
            return match[0]
        if target in omitted_media:
            return label + " (local capture omitted)"
        raise ValueError(f"{name} has an unresolved relative link: {location}")

    parts = re.split(r"(^`{3,}[^\n]*\n.*?^`{3,}[^\n]*(?:\n|$))", content, flags=re.M | re.S)
    return "".join(part if index % 2 else MARKDOWN_LINK.sub(process, part) for index, part in enumerate(parts))


def source_files(archive):
    files = {}
    omitted_media = set()
    for item in archive.infolist():
        if item.is_dir():
            continue
        name = item.filename
        path = PurePosixPath(name)
        suffix = path.suffix.lower()
        if (path.is_absolute() or ".." in path.parts or stat.S_ISLNK(item.external_attr >> 16)
                or PRIVATE_DIRS.intersection(path.parts) or path.name.startswith(".env")
                or suffix in PRIVATE_SUFFIXES):
            raise ValueError(f"Excluded artifact in tracked tree: {name}")
        if name == "AGENTS.md":
            continue
        if (name.startswith(SCREENSHOTS) or suffix in OMITTED_SUFFIXES) and name not in REQUIRED:
            omitted_media.add(name)
            omitted_media.update(str(parent) for parent in path.parents if str(parent).startswith(SCREENSHOTS))
            continue
        if item.file_size > 8 * 1024 * 1024:
            raise ValueError(f"Unexpected large candidate file: {name}")
        files[name] = archive.read(item)
    if missing := REQUIRED.difference(files):
        raise ValueError("Missing candidate files: " + ", ".join(sorted(missing)))
    return files, omitted_media


def build(output, ref):
    revision = subprocess.check_output(["git", "rev-parse", "--verify", "--end-of-options", ref + "^{commit}"],
                                       text=True).strip()
    export = subprocess.check_output(["git", "archive", "--format=zip", revision])
    with ZipFile(BytesIO(export)) as source:
        files, omitted_media = source_files(source)
    exists = set(files)
    exists.update(str(parent) for name in files for parent in PurePosixPath(name).parents)
    for name, content in files.items():
        if name.endswith(".md"):
            files[name] = rewrite_links(name, content.decode("utf-8-sig"), exists, omitted_media).encode("utf-8")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        for name, content in sorted(files.items()):
            file = ZipInfo(name)
            file.external_attr = 0o100644 << 16
            archive.writestr(file, content, compress_type=ZIP_DEFLATED)
    print(f"{len(files)} files from {revision} written to {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    try:
        build(args.output, args.ref)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
