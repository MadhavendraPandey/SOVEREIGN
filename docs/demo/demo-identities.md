# Synthetic demonstration identities

Each environment has five fixture principals, prefixed `IND` for industrial or `WK` for workshop. The CLI provisions a shared development-only password entered by the operator for these isolated identities. The browser harness generates a fresh transient secret. Fixture passwords stay outside the repository.

| Identity suffix | Fixture scope |
|---|---|
| `requester` | General catalogue, AI, workflow execution and proposal creation |
| `approver` | General catalogue and separate proposal review |
| `viewer` | General scoped catalogue and allowed read workflows |
| `specialist` | Viewer permissions with the restricted compartment |
| `auditor` | Domain security signals and recorded assurance evidence |

Operating department names are descriptive fixture data. The existing membership and compartment grants are the authorization policy.
