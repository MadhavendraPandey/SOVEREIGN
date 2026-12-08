# Laptop feasibility record

Inspection date 8 December 2026, Windows host. Hardware and service checks were read-only. A Python in-memory SQLite probe and wheel resolution were run separately. Working-set and capacity estimates below are planning allowances.

| Observed item | Inspection | Result |
|---|---|---|
| OS and CPU | Win32_OperatingSystem and Win32_Processor | Windows 11 Home Single Language, build 10.0.26300. Intel Core i7-14650HX, 16 cores, 24 logical processors. |
| Host memory | TotalVisibleMemorySize and FreePhysicalMemory | 16,473,260 KiB visible (15.71 GiB), 2,912,332 KiB free (2.78 GiB) at inspection. |
| GPU | nvidia-smi memory and driver query | RTX 5050 Laptop GPU, 8,151 MiB total, 5,790 MiB free, NVIDIA driver 591.44. |
| Project storage | Get-PSDrive D | 471,278,006,272 bytes free (438.91 GiB). This measures free space on the project volume. |
| Runtime | Python, sqlite3, Git CLI | CPython 3.13.14 x64, SQLite 3.50.4 with ENABLE_FTS5, Git 2.54.0.windows.1. |
| Optional container service | Docker client and engine version probe | Client 29.5.3 present. Linux engine named pipe unavailable. |
| Inference | Client version, configured loopback and model manifest | Ollama client 0.34.1 present. TCP connection to 127.0.0.1:11434 refused. Server version, loaded models and inference latency unverified. |
| Candidate model | Existing model directory declared by OLLAMA_MODELS | qwen2.5:3b manifest present, model layer length 1,929,903,008 bytes (1.80 GiB). Manifest SHA-256 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b. The inspection verified the layer length and the licence hash. Full weight integrity remains a live integration gate. |

## Planning envelope

| Resource | Estimated incremental demand | Admission or acceptance rule |
|---|---|---|
| Web process, SQLite, index and one browser tab | 0.25–0.75 GiB host RAM at demo scale | Run non-AI phases first. Record app private working set, browser delta and available system memory. |
| One GPU-backed 3B model, 2,048-token context | Budget 2.5–4 GiB dedicated VRAM including weights, buffers and KV cache. Allow 1–3 GiB additional host RAM for runner and staging. Offload and driver behavior can shift this split. | Before dispatch require ≥4 GiB available host RAM and ≥4 GiB free VRAM. Inspect /api/ps for other loaded models. Defer if a different model is resident, capacity is unknown or another workload would be displaced. |
| Whole demo | Estimated 1.25–3.75 GiB incremental host RAM with generation. One active generation. | During a run preserve ≥1 GiB available host RAM and ≥512 MiB dedicated VRAM headroom. Stop admitting new jobs on violation. Record cold load and any paging or CPU fallback. |
| Project disk | Budget 0.5–2 GiB for environment, corpus, WAL, evidence and a backup. Existing weights already occupy separate storage. | Check ≥2 GiB free before provisioning. Bound import and trace retention. Never delete another project's files to make room. |

The measured free VRAM clears the proposed preflight threshold. Free host RAM was 1.22 GiB below it. The non-AI design fits the measured free-memory envelope on paper. Live generation requires a fresh capacity reading and a reachable local endpoint. Neither model fit nor available throughput has been demonstrated.

## Isolated FTS5 observation

One private in-memory FTS5 table held 10,000 synthetic one-line maintenance records. A single warm-up query preceded 100 unique asset-token lookups in the same Python process. All 100 returned the expected row. Nearest-rank p95 was 0.0146 ms, median 0.0104 ms and maximum 0.0624 ms. SQLite reported 1,142,784 logical database bytes. These timings cover the SQLite call and fetch only. They exclude permissions, document parsing, cross-partition merge, disk access, HTTP and rendering. They cannot satisfy AC-14.

To repeat, use CPython 3.13.14 with its bundled sqlite3 module. Create an in-memory FTS5 table named probe with column doc. For i from 0 to 9999 insert the string `Synthetic maintenance record printer asset{i:05} registration check` formatted as a Python f-string, then commit. Warm up with asset00000. For each i in range(100) query asset number 97 × i formatted with five digits. Bind the token to `SELECT rowid FROM probe WHERE probe MATCH ? ORDER BY rank LIMIT 4`. Measure each execute-and-fetch with perf_counter_ns. Sort the 100 times and take element 94 for p95.

## Full application protocol for Phase 4

1. Record Windows build, Python/SQLite, power mode, driver, model digest, Ollama server version, context, parallelism, free RAM/VRAM and existing model residency. Use AC-14's 10,000 chunks split across both domains and both compartments. Include longer text, common terms and a denied query. Record fixture generator seed and chunk-length distribution.
2. Capture one cold load and 100 warm search requests through the normal authenticated route. Report nearest-rank p50/p95, query mix, denials and any timeouts. Keep search p95 ≤500 ms. Confirm known denied content never appears.
3. Run the 20 grounded questions and 10 unsupported questions with one active generation. Record time to first model token when observable, time to validated answer, prompt/eval counts and reason for failures. Target warm p95 ≤30 seconds for validated answers at ≤256 output tokens. Enforce a 60-second request deadline. Record cold results separately.
4. Sample private working set, available host memory and dedicated VRAM at one-second intervals from startup through idle, cold load and steady-state queries. Repeat three runs. Report peak and minimum headroom, hardware offload and observed paging. No performance gate passes when quality or access isolation fails.
5. If admission fails, continue browse/search only. Resample during a quieter session. Changing another process, unloading its model, or modifying shared Ollama configuration is outside the benchmark procedure.
