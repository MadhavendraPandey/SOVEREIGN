# Dataset reference

Counts below are per domain before operational work orders. Both domains start with two source revisions.

| Profile | Added stations | Catalogue objects | Relationships | Active sources | Chunks |
|---|---:|---:|---:|---:|---:|
| Quick | 2 | 16 | 15 | 12 | 12 |
| Standard | 8 | 52 | 51 | 42 | 42 |
| Capacity | 25 | 154 | 153 | 127 | 5,000 |

The capacity profile uses both domains. Each station adds one stock row. Base inventory contains three industrial SKU rows and two workshop rows. General requests exclude the restricted fifth document for each station. Use `python -m sovereign.demo status --name showcase` for seed-time database counts and generated content hashes.
