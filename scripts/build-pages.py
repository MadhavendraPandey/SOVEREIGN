"""Build the static Pages artifact from reviewed site files and public fixture fields."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
SITE_FILES = ("index.html", "demo.html", "docs.html", "site.css", "demo.js")
DOMAINS = {"industrial": "Cedar Glass", "workshop": "Harbour Office"}
FONTS = ("inter", "cormorantgaramond", "ibmplexmono")


def scenario(domain, label):
    fixture = json.loads((ROOT / f"docs/research/fixtures/{domain}.json").read_text(encoding="utf-8"))
    if fixture["synthetic"] is not True or fixture["domain"] != domain:
        raise ValueError(f"Expected the reviewed synthetic fixture for {domain}")
    expected = fixture["expected"]
    objects = {item["id"]: item for item in fixture["objects"] if item["compartment"] == "general"}
    asset = objects[expected["proposed_action"]["target"]]
    source = next(item for item in fixture["sources"]
                  if item["id"] == expected["visible_source"] and item["compartment"] == "general"
                  and item["asset_id"] == asset["id"] and item["revision"] == expected["citation_revision"])
    document = objects[source["document_id"]]
    facility = next(objects[edge["from"]] for edge in fixture["edges"]
                    if edge["type"] == "contains" and edge["to"] == asset["id"] and edge["from"] in objects)
    if expected["answer_contains"] not in source["text"]:
        raise ValueError(f"The scripted fact is absent from the reviewed source for {domain}")
    return {
        "name": label,
        "asset": {key: asset[key] for key in ("id", "name")},
        "facility": {key: facility[key] for key in ("id", "name")},
        "source": {"title": document["name"], **{key: source[key] for key in ("id", "revision", "text")}},
        "question": expected["question"],
        "fact": expected["answer_contains"],
        "proposal": expected["proposed_action"]["title"],
    }


def build(output):
    fixtures = {key: scenario(key, name) for key, name in DOMAINS.items()}
    output.mkdir(parents=True)
    assets = output / "assets"
    fonts = assets / "fonts"
    fonts.mkdir(parents=True)
    for name in SITE_FILES:
        shutil.copyfile(ROOT / "site" / name, output / name)
    for name in ("sovereign.svg", "sovereign-mark.svg", "theme.css", "theme.js"):
        shutil.copyfile(ROOT / "sovereign/static" / name, assets / name)
    for name in ("operations.png", "knowledge-graph.png", "reports.png"):
        shutil.copyfile(ROOT / "docs/screenshots/preview" / name, assets / name)
    font_source = ROOT / "sovereign/static/fonts"
    digests = {}
    for line in (font_source / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        digest, filename = line.split()
        digests[filename] = digest
    for name in FONTS:
        for suffix in (".ttf", "-OFL.txt"):
            filename = name + suffix
            content = (font_source / filename).read_bytes()
            if hashlib.sha256(content).hexdigest() != digests[filename]:
                raise ValueError(f"Font or licence checksum mismatch: {filename}")
            (fonts / filename).write_bytes(content)
    (output / "demo-data.json").write_text(json.dumps(fixtures, indent=2), encoding="utf-8", newline="\n")
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New output directory that will contain only the Pages artifact")
    build(parser.parse_args().output)
