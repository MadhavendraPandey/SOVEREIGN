# Demo A · Cedar Glass corporate operations

**Setup.** Use a fresh `standard` snapshot containing `industrial`, an already running local Ollama listener and the reviewed registry. Sign in as `IND-requester`, then `IND-approver` for the separate decision. [Quick start](../../QUICKSTART.md) · [Fixture identities](demo-identities.md)

1. Sign in to the industrial dashboard. Choose **Equipment** in the workspace navigation and search for `IND-E7-01`. Open station 01 and inspect the facility link and current schedule, manual and inventory documents.
2. On the schedule `IND-D7-01-1`, open **Ask the local assistant** and ask “On what date does station 01 require filter inspection?” Follow the citation and check revision 1 and **2 April 2032** against the source.
3. Return to station 01 and choose **Run an operational workflow**. Run **Inventory availability**. Expand **analyze stock** and verify `IND-FILTER-01`, one on hand, three required and a shortage of two. Run **Maintenance assessment** and expand its completion result to inspect source references and the stock dependency.
4. In the explorer open `IND-E1`, the carton label printer. Ask “When is the registration check due?” and inspect the verified quotation. From the equipment open **Run an operational workflow**, choose **Maintenance request creation** and set **Draft source** to **Configured local model**. Start and advance. Check that the receipt is pending with no human decision recorded.
5. Use **Profile → Sign out**. Sign in as `IND-approver`, open **Notifications** or **Approvals**, and review the exact proposal's digest and evidence. Select **Approve exact proposal**. Follow the receipt to the generated work order and open its lineage.
6. Return as `IND-requester`. Search for **proposal executed**, open the relevant execution audit result and confirm the separate reviewer on the matched event.

**Expected evidence.** One approved order for this newly submitted proposal, a persisted receipt and a matching audit event. The model drafts a constrained proposal. The typed action is a local SQLite record. Use a focused schedule question because compound queries are subject to the open quality gate. [Integrated demonstration evidence](../benchmarks/delivery-validation.md)
