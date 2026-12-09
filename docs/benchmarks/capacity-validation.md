# Capacity validation · 9 December 2026

Windows x64 CPython 3.13.14, stock Waitress and SQLite. The generated dataset contained 5,000 chunks for industrial and 5,000 chunks for workshop, distributed over both visibility compartments. The native application ran from the wheel-only virtual environment. The benchmark warmed each authenticated session, then performed 100 sequential keyword searches, 100 graph reads and 100 keyword searches over four concurrent sessions. The restricted document probe returned 404. The benchmark used an asset-anchored query mix with common maintenance words.

| Measurement | Result |
|---|---:|
| SQLite main file | 10,235,904 bytes |
| Migrate and seed | 556 ms |
| Waitress startup through four authenticated logins | 541 ms |
| Sequential search p50 / p95 | 87.68 / 145.19 ms |
| Graph API p50 / p95 | 7.24 / 26.0 ms |
| Concurrent search p50 / p95 | 120.47 / 154.51 ms |
| Concurrent throughput | 29.2 requests/s |
| Python process CPU / peak working set | 16.016 CPU seconds / 81.6 MiB |
| Host available RAM / device-wide GPU use | 3,670–4,657 MiB / 1,338–3,257 MiB over 25 samples |

The AC-14 warm search threshold of 500 ms p95 passed for this corpus. GPU and RAM figures include background workloads. This run measured the keyword path and graph API. See the browser evidence for graph document timing and live inference on the standard profile.

```powershell
.runtime/phase7-offline/venv/Scripts/python -m tests.capacity_demo --output .runtime/phase7-offline/capacity.json
```

[Disconnected deployment scope](disconnected-deployment.md)
