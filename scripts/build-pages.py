"""Build the static Pages artifact from reviewed site files and public fixture fields."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
from pages_content import DOCS, PLATFORM, capability, docs, engineering, platform_overview, shell, showcase


ROOT = Path(__file__).resolve().parents[1]
SITE_FILES = ("site.css", "experience.css", "experience.js", "demo.js", "ontology.js", "marketing.css", "marketing.js")
PUBLIC_MEDIA = ("industrial.webp", "aerospace.webp", "archive.webp", "walkthrough.webp", "walkthrough.webm")
DOMAINS = {"industrial": "Cedar Glass", "workshop": "Harbour Office"}
FONTS = ("inter", "cormorantgaramond", "ibmplexmono")


def scenario(domain, label, stock):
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
        "source": {"title": document["name"], "document": document["id"],
                   **{key: source[key] for key in ("id", "revision", "text")}},
        "question": expected["question"],
        "fact": expected["answer_contains"],
        "proposal": expected["proposed_action"]["title"],
        "stock": [{key: row[key] for key in ("sku", "label", "on_hand", "required")} for row in stock
                  if row["compartment"] == "general" and row["asset"] == asset["id"]],
    }


def graph_records(case):
    facility, asset, source = (case[key] for key in ("facility", "asset", "source"))
    prefix = asset["id"].split("-")[0]
    organisation, requirement, order = (f"{prefix}-{kind}" for kind in ("ORG", "REQ", "SIM-WO-01"))
    nodes = [
        dict(id=organisation, type="Organisation", name=case["name"], description="Fictional operating environment."),
        dict(**facility, type="Facility", description="Synthetic facility containing the inspected equipment."),
        dict(**asset, type="Equipment", description="Equipment linked to the current maintenance evidence."),
        dict(id=source["document"], type="Document", name=source["title"],
             description=f"{source['id']} · revision {source['revision']}", evidence=source["text"]),
        dict(id=requirement, type="Maintenance requirement", name=f"Inspection due {case['fact']}",
             description=case["question"], evidence=source["text"]),
        dict(id=order, type="Work order", name=case["proposal"],
             description="Illustrative simulated order after separate human review.", guide=True),
    ]
    edges = [
        [organisation, "operates", facility["id"]], [facility["id"], "contains", asset["id"]],
        [source["document"], "describes", asset["id"]], [source["document"], "records", requirement],
        [requirement, "applies to", asset["id"]], [order, "fulfils", requirement], [order, "targets", asset["id"]],
    ]
    for item in case["stock"]:
        part = item["sku"]
        stock = f"{prefix}-STOCK-{part}"
        nodes.extend([
            dict(id=part, type="Component", name=item["label"], description="Supply item referenced by the inventory fixture."),
            dict(id=stock, type="Inventory", name=f"Stock for {part}",
                 description=f"{item['on_hand']} on hand · {item['required']} required"
                             f" · {max(item['required'] - item['on_hand'], 0)} shortfall"),
        ])
        edges.extend([[stock, "counts", part], [asset["id"], "uses stock for", part]])
    return dict(nodes=nodes, edges=edges, focus=asset["id"])


def write_text(path, content):
    path.write_text(content, encoding="utf-8", newline="\n")


def build(output):
    stock = json.loads((ROOT / "docs/research/fixtures/operations.json").read_text(encoding="utf-8"))
    if stock["synthetic"] is not True:
        raise ValueError("Expected reviewed synthetic operations fixture")
    fixtures = {key: scenario(key, name, stock[key]) for key, name in DOMAINS.items()}
    output.mkdir(parents=True)
    assets = output / "assets"
    fonts = assets / "fonts"
    fonts.mkdir(parents=True)
    for name in SITE_FILES:
        shutil.copyfile(ROOT / "site" / name, output / name)
    home_template = (ROOT / "site/index.html").read_text(encoding="utf-8")
    platform_template = (ROOT / "site/platform.html").read_text(encoding="utf-8")
    demo_template = (ROOT / "site/demo.html").read_text(encoding="utf-8")
    write_text(output / "index.html", shell(
        "Intelligence for the world you operate in",
        "Bring information, people and decisions together through AI that works within your organisation.",
        home_template, scripts=("marketing.js",), styles=("marketing.css",)))
    write_text(output / "platform.html", shell(
        "Platform", "Explore connected records, local AI and independently reviewed work.",
        platform_overview(platform_template, fixtures["industrial"]), scripts=("ontology.js",)))
    write_text(output / "demo.html", shell("Browser demo", "Guided browser simulation with synthetic maintenance records.", demo_template, "demo.html", scripts=("demo.js",)))
    write_text(output / "docs.html", shell("Documentation", "Installation, architecture, evidence and limitations.", docs(), "docs.html"))
    write_text(output / "engineering.html", shell("Engineering evidence", "Measurements, methods and open acceptance gates.", engineering()))
    for slug, title, summary, *_ in DOCS:
        write_text(output / f"docs-{slug}.html", shell(title, summary, docs(slug), "docs.html"))
    write_text(output / "showcase.html", shell("Showcase", "Search synthetic operational scenarios.", showcase(), "showcase.html"))
    for item in PLATFORM:
        slug, name = item[:2]
        write_text(output / f"{slug}.html", shell(name, item[2], capability(item, fixtures["industrial"]), f"{slug}.html",
                                                  scripts=("ontology.js",) if slug == "ontology" else ()))
    for name in ("sovereign.svg", "sovereign-mark.svg", "theme.css", "theme.js"):
        shutil.copyfile(ROOT / "sovereign/static" / name, assets / name)
    for name in ("operations.png", "knowledge-graph.png", "reports.png"):
        shutil.copyfile(ROOT / "docs/screenshots/preview" / name, assets / name)
    media_source = ROOT / "site/media"
    media_inventory = (media_source / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    media_digests = {name: digest for digest, name in (line.split() for line in media_inventory)}
    for name in PUBLIC_MEDIA:
        content = (media_source / name).read_bytes()
        if hashlib.sha256(content).hexdigest() != media_digests.get(name):
            raise ValueError(f"Public media checksum mismatch: {name}")
        (assets / name).write_bytes(content)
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
    write_text(output / "demo-data.json", json.dumps(fixtures, indent=2))
    write_text(output / "ontology-data.json", json.dumps({key: graph_records(case) for key, case in fixtures.items()}, indent=2))
    (output / ".nojekyll").touch()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New output directory that will contain only the Pages artifact")
    build(parser.parse_args().output)
