# Demo B · Harbour Office aerospace administration

**Setup.** Use a fresh `standard` snapshot containing `workshop`, the configured local listener and reviewed model registry. The requester, specialist and reviewer are `WK-requester`, `WK-specialist` and `WK-approver`. This fixture describes a fictional ground-equipment workshop and records room. [Setup](../../QUICKSTART.md) · [Scenario](aerospace-scenario.md)

1. As `WK-requester`, choose **Equipment** from the workshop dashboard's navigation. Open `WK-E7-01` and inspect its graph and general manual. The record references a replaceable cartridge and an airflow sensor in source text.
2. Open the schedule `WK-D7-01-1` and ask “On what date does station 01 require filter inspection?” Open the verified citation. Expected evidence is **2 April 2032**, revision 1. The restricted register does not appear in the requester's graph or search.
3. Open `WK-E1` and ask “When is the filter inspection due?” Verify **19 March 2031** against the cited revision. Use the maintenance assessment workflow to inspect its evidence and condition results. Open **Reports** for the equipment and download the HTML report if desired.
4. Start **Maintenance request creation** with **Configured local model** as the draft source. Verify the pending receipt. Sign out through **Profile**, sign in as `WK-approver` and approve the exact proposal from **Approvals**. Reopen the receipt and use the work-order and audit links.
5. Compare source scope using `WK-specialist`. From the workshop open `/domains/workshop/sources/WK-S7-01-5/1` and verify the **Restricted** label. The same route is denied under `WK-requester`. Return to the requester's account for their owned execution audit.

**Expected evidence.** General and restricted readings differ by fixture grant. A separate approver is required before the local work-order effect. Source and component information is invented, text-based and limited to administrative maintenance. [Fixture and browser evidence](../benchmarks/demonstration-validation.md)
