from dataclasses import asdict, dataclass

from .db import canonical
from .errors import Problem, missing
from .identity import Access, digest, scope
from .ingest import identifier, shape


@dataclass(frozen=True)
class Agent:
    id: str
    capabilities: tuple[str, ...]
    compartments: tuple[str, ...]
    tools: tuple[str, ...]


@dataclass(frozen=True)
class Workflow:
    id: str
    title: str
    agent: Agent
    steps: tuple[str, ...]
    version: int = 1

    @property
    def approval(self):
        return "stage_proposal" in self.steps

    @property
    def fingerprint(self):
        return digest(canonical(asdict(self)))

    def policy(self, db, account, domain, *, step=None):
        if step is not None and (step not in self.steps or step not in self.agent.tools):
            raise missing()
        access = scope(db, account, domain, "workflow_run")
        for capability in self.agent.capabilities:
            scope(db, account, domain, capability)
        return Access(domain, tuple(c for c in access.compartments if c in self.agent.compartments), account)

    def parse(self, value):
        try:
            shape(value, ("asset",), ("draft", "model") if self.approval else ())
            identifier(value["asset"])
            if value.get("draft", "template") not in ("template", "local_ai"):
                raise ValueError()
            if "model" in value and value.get("draft") != "local_ai":
                raise ValueError()
            if "model" in value:
                identifier(value["model"])
        except (ValueError, Problem):
            raise Problem(400, "invalid_workflow_input", "Invalid workflow input.") from None
        return value


MAINTENANCE = Agent("maintenance-assessor", (), ("general", "restricted"),
                    ("asset_context", "document_evidence", "inventory_snapshot", "assess"))
STORES = Agent("inventory-analyst", (), ("general",), ("asset_context", "inventory_snapshot", "analyze_stock"))
COMPLIANCE = Agent("document-reviewer", (), ("general", "restricted"),
                   ("asset_context", "document_evidence", "compare_evidence"))
REQUEST = Agent("maintenance-requester", ("workflow_propose",), ("general",),
                ("asset_context", "document_evidence", "inventory_snapshot", "plan_request", "stage_proposal"))
REPORT = Agent("administrative-reporter", (), ("general",),
               ("asset_context", "inventory_snapshot", "document_evidence", "compile_report"))

WORKFLOWS = {item.id: item for item in (
    Workflow("maintenance-assessment", "Equipment maintenance assessment", MAINTENANCE, MAINTENANCE.tools),
    Workflow("inventory-availability", "Inventory availability analysis", STORES, STORES.tools),
    Workflow("document-compliance", "Document compliance review", COMPLIANCE, COMPLIANCE.tools),
    Workflow("maintenance-request", "Maintenance request creation", REQUEST, REQUEST.tools),
    Workflow("administrative-report", "Administrative report generation", REPORT, REPORT.tools),
)}


def definition(name):
    item = WORKFLOWS.get(name)
    if item is None:
        raise missing()
    return item


CATEGORIES = ("inspection", "service_review")
COMPLIANCE_TERMS = {"industrial": ("registration check", "record"),
                    "workshop": ("filter inspection", "file")}
EVIDENCE_QUERY = {"industrial": "registration check inspection report record servicing",
                  "workshop": "filter inspection service receipt facilities"}
