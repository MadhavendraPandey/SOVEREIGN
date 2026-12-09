# Synthetic data design

The generator reuses the two stable domain identifiers, their validated Phase 6 starter fixtures and the existing signed-in roles. `WK` remains the route and fixture identifier for Harbour Office aerospace administration. Each added station links by typed containment to its facility. Five document objects describe the station. Each one has an actual revisioned source for schedule, condition and history, manual and components, inventory and supplier, or compliance and approval. The related SKU also exists in the operational inventory table.

Department, component and supplier facts are represented in the linked records. They do not add new ontology node types. Classification, composition and stock refer to the same equipment ID. Approval requests, work orders and execution audit records are produced by actual application operations.

The generator uses fixed loops and identifiers with per-station quantities and dates. Stable content produces the same digest when reprovisioned. Credentials, runtime timestamps and generated work-order IDs are independent of fixture reproducibility. Reset switches the active snapshot atomically without deleting databases.
