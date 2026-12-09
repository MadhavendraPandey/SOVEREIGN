# Administration and governance

**Workspace access** shows the signed-in account's current organisation, role, compartment assignments and effective capabilities. Approval eligibility follows the existing reviewer role and separation-of-duties checks. Document status and classification remain visible in the scoped catalogue and lineage. Security auditors can reach the existing assurance findings and domain counters.

**Agent catalogue** shows the workflow definitions available to this account, approved tools in execution order, fixed configuration version, classification ceiling, required capabilities and approval requirements. From a workflow or assistant form the operator chooses among registered chat models. The server validates and pins the selection for the run or session.

**Local models** displays configured aliases, digests, role, context and output budgets. Its CSRF-protected check performs a bounded read-only call to the configured loopback listener. It shows live availability and quantization for configured tags only, plus digest match and local-artifact eligibility. Recorded inference configurations and measurements come from still-visible owned sessions. Availability notifications record the caller's first check and subsequent observed changes. This is an on-demand view.

Account provisioning, role and classification changes, deployment settings, model registry modification and global administrative audit remain operator CLI or file operations. The browser has no account-administration role. The application never manages the Ollama installation or model store. [Deployment](development.md) · [Inference setup](rag.md)
