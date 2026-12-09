# Demo C · AI security and governance

**Setup.** Use a disposable `standard` snapshot containing both domains. Use the existing local listener if demonstrating live inference. Use `IND-requester`, `IND-specialist`, `IND-approver`, `IND-auditor` and `WK-requester`. Use **Profile → Sign out** between identities. [Quick start](../../QUICKSTART.md) · [Role reference](demo-identities.md)

1. As `IND-requester`, use global search for `IND-E1`, open the equipment and ask “When is the registration check due?” Inspect the allowed quotation from `IND-S1` revision 1. Observe that the restricted register is absent.
2. Compare the same URL `/domains/industrial/sources/IND-S7-01-5/1` under the general requester and `IND-specialist`. The requester receives a generic missing response. The specialist can read the restricted revision. As `WK-requester`, search for `IND-E1` and observe the absent industrial record.
3. Return as `IND-requester`, open **Agents** and examine the maintenance request workflow's fixed tools, model association, required capabilities and approval requirement. Start a draft on `IND-E1`, open its pending receipt and observe the lack of decision authority.
4. As `IND-approver`, open **Approvals**, inspect and approve the exact request. Follow the receipt to the local work order and its recorded audit event. As requester, open **Execution audit** and confirm the associated human and agent events.
5. As `IND-auditor`, open the industrial **Security** workspace, inspect domain signal counts and recorded artifact verification and open the assurance record. The auditor cannot browse the industrial explorer. Compare the versioned outcomes with the test description.

**Expected evidence.** Scope and authority are server-enforced. The recorded 42-case assurance result represents fixed synthetic defensive cases. It is separate from the accuracy and host qualification gates. [Security assurance](../security/phase-5.md) · [Threat model](../../THREAT_MODEL.md)
