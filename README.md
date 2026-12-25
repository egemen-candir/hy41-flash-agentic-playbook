# Hy4.1-Flash Agentic Planner Playbook

Empirical field notes, **6-model Planner showdown**, **end-to-end hybrid loop benchmarks**, **7-model Reviewer shootout**, and drop-in recipes for running **Tencent `Hy4.1-Flash` (`4bpw`, `Sushi 2.0` + `DFly2.1` + NVMe Engram)** as a **local Planner / Orchestrator** on **Apple M5 Max (128 GB)** — paired with a **single RTX 3090 (24 GB)** running **`Meta Muse-Glimmer-1.5-30B-INT4`** as the Builder.

> **Part 3 of the Local Coding Loop Series:**
> 1. [`qwen4-agentic-playbook`](https://github.com/egemen-candir/qwen4-agentic-playbook) — taming `Qwen4-35B-A3B` on one RTX 3090 with tight thinking caps and penalties.
> 2. [`muse-glimmer-agentic-playbook`](https://github.com/egemen-candir/muse-glimmer-agentic-playbook) — solving the **local Builder seat** on one RTX 3090 (`23/23` Gate PASS, `0` retries, uncapped reasoning).
> 3. **`hy41-flash-agentic-playbook` (this repo)** — solving the **local Planner seat** on Apple M5 Max (`128 GB`). Paired with the 3090 `Muse-Glimmer-1.5` Builder and Cloud `Gemini Helium` Reviewer, **`Hy4.1-Flash` matches Cloud `Gemini-4-Neon` on full Iteration-1 wall time (`42.5m` vs `42.4m`) with `0` production code bugs across `3 / 3` runs** — freeing 100% of frontier cloud planning quota. **Equally important:** we also tested `Hy4.1-Flash` on the **Reviewer seat**, where it scored **`0 / 8`** critical code bugs (including a false `PASS`), proving why seat specialization matters.

![Local Planner Showdown — Apple M5 Max 128GB vs Cloud Frontier](assets/local_planner_showdown_m5max.jpg)

---

## Benchmark Setup (Same Locked Real-Repo Stage)

Every run across all 3 playbooks starts from the exact same clean git commit of a private multi-module Python data-engineering repository:
- **Context & Scale:** `130K–260K` live token context over a **`22.8M`-row Parquet data lake** (read-only), requiring predicate pushdown (`filters=`) to avoid multi-minute full-table scans.
- **Planner Seat Task:** Read the stage specification + codebase, audit parquet schemas read-only, and emit a strict JSON decomposition into `4–5` self-contained implementation packets (`orchestrator_packets.json`) with exact file targets, edge cases, and verification commands.
- **Full-Loop End-to-End Validation:** Execute every generated plan sequentially in fresh sessions on a **Desktop `1× RTX 3090 (24 GB)`** running `Muse-Glimmer-1.5-30B-INT4` (`llama.cpp Q4_K + DFlash-2, 256K q8_0 KV, high uncapped`), run a **`197`-test regression gate** across 3 packages, and audit the final diff with an independent **Cloud `Gemini Helium`** Reviewer.
- **Hardware Tested:**
  - **Planner Host:** MacBook Pro **`Apple M5 Max (128 GB Unified Memory)`** running **`Sushi 2.0` (`feat/hy41-flash`)**, `Sushi v1.11.x`, and `oMLX`.
  - **Builder Host:** Desktop Linux **`1× NVIDIA RTX 3090 (24 GB)`** running upstream `llama.cpp` + `DFlash-2`.

---

## 1. Planner-Only Speed Showdown (`6` Models, `27` Verified Runs)

Full per-run telemetry is published in [`data/planner_benchmarks.csv`](data/planner_benchmarks.csv).

| Planner Model | Host / Engine | `N` | Plan Wall Med (Range) | Packets | Plan Size | Think % | Live Decode (`tok/step`) | Mac RAM |
|---|---|---:|---|---:|---:|---:|---:|---:|
| **Cloud Ref: `Gemini-4-Neon`** | Cloud API (`agy`) | `8` | **`7.1m`** (`6.0–7.9m`) | `4` (`8/8`) | `57 KB` | — | Cloud | — |
| **★ `#1 Local`: `Hy4.1-Flash`** | **M5 Max · `Sushi 2.0` `4bpw` `DFly2.1` `262K`** | **`3`** | **`9.2m`** (`8.3–13.1m`) | `4, 4, 5` | `48 KB` | **`36%`** | **`77.8 t/s`** (`3.87–4.25`) | **`85.1 GB`** (`0` swap) |
| `Qwen4-35B-A3B` (`8K` cap) | M5 Max · `oMLX` `iq8` `MTP` `262K` | `4` | `10.6m` (`7.8–11.4m`) | `5` (`4/4`) | `50 KB` | `65%` | — | — |
| `NemoChonk-Nano-95B` (`High`) | M5 Max · `Sushi v1.11` `384K` | `5` | `13.0m` (`10.1–14.8m`) | `5` (`5/5`) | `35 KB` | `71%` | `84.4 t/s` (`1.46`) | `54.5 GB` |
| `DeepSeek-V4.1` (`Med + 4K`) | M5 Max · `Sushi v1.11` `262K` | `3` | `13.0m` (`11.4–20.2m`) | `5, 5, 4` | `44 KB` | `52%` | `60.6 t/s` (`3.23`) | `115.9 GB` *(tight)* |
| `Hy4.0-Flash` (`High`, prior gen) | M5 Max · `Sushi` `256K` | `4` | `14.0m` (`12.3–20.6m`) | `4` (`4/4`) | `36 KB` | `43%` | — | — |

**Generation-over-generation jump:** `Hy4.1-Flash` cut median planning wall time by **`-34%`** vs `Hy4.0-Flash` (`14.0m → 9.2m`), runs **`~29%` faster** than both `DeepSeek-V4.1` and `NemoChonk-95B` (`9.2m` vs `13.0m`), and leaves **`43.2 GB` of Unified Memory free** (vs `DeepSeek-V4.1` hugging the `116 GB` ceiling).

---

## 2. End-to-End Hybrid Loop (`Planner` + `3090 Muse` + `Gate` + `Helium`)

Planning speed means nothing if sloppy packets stall or break the downstream Builder. All `16` full end-to-end runs are in [`data/full_loop_hybrid_benchmarks.csv`](data/full_loop_hybrid_benchmarks.csv).

![Planner Speed and End-to-End Hybrid Loop](assets/planner_walltime_and_full_loop.png)

| Full Stack (`Planner` → `3090 Muse` → `Gate` → `Helium`) | `N` | Gate PASS | Retries | Orch Med | Builder Med (Range) | Full Iter-1 Med (Range) | Prod Code Bugs (`HEL`) | Code + Tests Clean |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Cloud `Gemini-4-Neon` + `Muse T=0`** | `3` | `3/3` | `0` | `6.6m` | `29.9m` (`23.4–30.6m`) | **`42.4m`** (`36.4–42.6m`) | `3` (`1/3` zero) | `1/3` (`PASS(0)` R3) |
| **★ Mac `Hy4.1-Flash` + `Muse T=0`** | **`3`** | **`3/3`** | **`0`** | **`9.2m`** | **`28.4m`** (`26.9–37.1m`) | **`42.5m`** (`42.3–55.6m`) | **`0` (`3/3` zero!)** | **`2/3` (`R2`, `R3` docs-only)** |
| **Cloud `Gemini-4-Neon` + `Muse T=1.0`** | `5` | `5/5` | `0` | `7.2m` | `31.6m` (`26.6–33.0m`) | `45.5m` (`38.1–46.6m`) | `1` (`4/5` zero) | `3/5` |
| Mac `DeepSeek-V4.1` + `Muse T=1.0` | `3` | `3/3` | `0` | `13.0m` | `37.7m` (`29.9–60.4m`) | `55.4m` (`48.5–95.4m`) | `8` (`0/3` zero) | `0/3` *(R3 `cmd_check` crash)* |
| Mac `NemoChonk-95B` + `Muse T=1.0` | `2` | **`1/2`** | `0` | `13.1m` | `33.6m` (`33.1–34.1m`) | `53.3m` *(R2 FAIL)* | `7` (`0/2` zero) | `0/2` *(R2 Gate FAIL)* |

### What Happened Inside `Hy4.1-Flash` + `Muse` (`3/3`)
- **`R1` (`8.3m` orch + `28.4m` bld + `2.1m` gate + `3.7m` HEL = `42.5m`):** `0` production code bugs (2 test-fixture flaws + 1 doc count fix). Even though `R1` warned about the `22.8M`-row table without explicit PyArrow filter code, `Muse` kept the scan packet to `9.8m`.
- **`R2` (`9.2m` orch + `26.9m` bld + `2.1m` gate + `4.1m` HEL = `42.3m`):** **`0` production code bugs AND `0` test bugs** — Helium returned a **100% docs-only** fix plan.
- **`R3` (`13.1m` orch + `37.1m` bld + `2.1m` gate + `3.1m` HEL = `55.6m`):** **`0` production code bugs AND `0` test bugs** — Helium again returned a **100% docs-only** fix plan. The only trade-off vs `Neon` is occasional 5-packet splits (`R3`) widening the upper wall-time tail by ~`13m`.

---

## 3. Honest Caveat: Why `Hy4.1-Flash` Failed the Reviewer Seat (`0 / 8`)

We ran a **7-model Reviewer Shootout** auditing the exact same 3 Gate-PASSED builds containing **`8` independently verified critical code/test bugs** (multi-CIK look-ahead, `RangeIndex` dict bug breaking both reporting scripts, anchorless normalization bug, `O(N×M)` `~87h` loop, wrong split-basis assertions). Full data in [`data/reviewer_shootout_7models.csv`](data/reviewer_shootout_7models.csv).

![7-Reviewer Shootout: Why Hy4.1-Flash Is a Planner, Not a Reviewer](assets/reviewer_shootout_7models.png)

| Reviewer | Host | Median Wall | `R1` | `R2` | `R3` | Critical Code/Test Bugs Caught |
|---|---|---:|---|---|---|---:|
| **`Gemini-4-Neon`** | Cloud | `7.4m` | `NEED(5)` · `7.4m` | `NEED(3)` · `6.8m` | `NEED(4)` · `8.2m` | **`7 / 8` (`88%`)** |
| **`GPT-6.1-Sol`** *(ref)* | Cloud | `7.4m` *(N=2)* | *quota* | `NEED(4)` · `6.5m` | `NEED(6)` · `8.2m` | **`5 / 6` (`83%`)** *(R2–R3)* |
| **★ `Gemini Helium`** | Cloud | **`3.3m`** | `NEED(3)` · `3.6m` | `NEED(5)` · `3.1m` | `NEED(5)` · `3.3m` | **`4 / 8` (`50%`)** *(Best default)* |
| `DeepSeek-V4.1` | Mac M5 Max | `25.1m` | `PASS(0)` *(false)* | `NEED(3)` | `NEED(5)` | `3 / 8` (`38%`) |
| `Gemini-4-Hydrogen` *(ref)* | Cloud | `3.2m` | `PASS(0)` *(false)* | `NEED(4)` | `NEED(1)` | `3 / 8` (`38%`) |
| `NemoChonk-Nano-95B` | Mac M5 Max | `17.3m` | `NEED(3)` | `NEED(4)` | `NEED(4)` | `1 / 8` (`13%`) |
| **`Hy4.1-Flash`** | Mac M5 Max | `11.4m` | `NEED(3)` · `11.4m` | **`PASS(0)` *(false)*** | `NEED(1)` · `11.4m` | **`0 / 8` (`0%`)** |

**Why it happened:** `Hy4.1-Flash` was thorough at verifying report numbers, CLI logs, and file citations — catching 3 real report/trace issues on `R1` and a line-number typo on `R3` — but it **never chased down Python/pandas logic defects** and issued a **false `PASS`** on `R2` despite a broken `RangeIndex` lookup affecting both reporting scripts.

**Takeaway:** Seat specialization beats trying to force one local model into every role.
- **Human-facing Architecture / PRD Chat:** Frontier Cloud (`Gemini-4-Neon`)
- **Automated Loop Planner:** **Mac M5 Max `Hy4.1-Flash`** (`9.2m` med, `$0` cloud quota)
- **Automated Loop Builder:** **RTX 3090 `Muse-Glimmer-1.5`** (`llama.cpp Q4_K + DFlash-2, T=0`, `28.4m` med, `$0` cloud quota)
- **Automated Loop Reviewer:** **Cloud `Gemini Helium`** (`3.3–4.1m`, catches real code bugs without burning `Neon` quota)

---

## 4. Architecture & Hardware Notes (M5 Max + 3090)

1. **Keep `Hy4.1-Flash` on the INTERNAL Mac NVMe:** `ashe-wb/Hy4.1-Flash-Sushi-STQ-4bpw` (`135.9 GiB`) keeps **all `512/512` routed experts + trunk + `DFly2.1` 100% resident in Unified Memory (`~85.1 GB`, `0 MB` swap)** while streaming `60.2 GiB` of `sym_i8_row` Engram tables sparsely from disk. Archive *inactive* models (`DeepSeek`, `NemoChonk`, `Qwen4`) to an external Thunderbolt NVMe enclosure if you need space, but always serve `Hy4.1-Flash` from the internal Macintosh HD SSD.
2. **Why Both Machines Have Headroom for 2 Parallel Projects:**
   - **Mac M5 Max (`Hy4.1-Flash`):** Because of its hybrid SSM/GDN architecture, a `262,144`-token slot uses only **`248 MB` of KV cache** with **`43.2 GB` RAM free** (`batching.supported: true`). Launching with `MAX_CONCURRENT=2` avoids prefix-cache eviction when 2 projects overlap.
   - **Desktop `1× RTX 3090` (`Muse-Glimmer-1.5`):** Because 39 of 52 layers use a `2,048`-token sliding window and only 13 layers are full attention (`head_count_kv=2, head_dim=128`), a full `262,144`-token `q8_0` KV slot costs only **`~1.77 GiB`**, leaving **`~5.2 GiB` VRAM free** at `-np 1` (`18.8 / 24.0 GiB`). On `llama.cpp`, `-np 2 -c 524288` (`2 × 256K` slots) fits inside 24 GB VRAM (`~21.3 GiB`) with multi-slot `DFlash-2` active. *(Note: `Strata` is single-slot; use `llama.cpp` for concurrent builds.)*

---

## Drop-In Runnable Recipes

### 1. Build `Sushi 2.0` (`feat/hy41-flash`) on Mac M5 Max
```bash
git clone -b feat/hy41-flash https://github.com/beamivalice/sushi.git
cd sushi
# Build in Release mode per Sushi README, then confirm `sushi --version`
```

### 2. Set macOS Wired Memory & High Power Limits (128 GB Mac)
```bash
./recipes/macos_memory_limits.sh
```

### 3. Serve `Hy4.1-Flash` (`262K` `kv8`, `DFly2.1`, `112 GB` budget)
```bash
# Single stream (default)
./recipes/mac_m5max_sushi_hy41_serve.sh

# Dual concurrent streams (for 2 parallel coding loops)
MAX_CONCURRENT=2 ./recipes/mac_m5max_sushi_hy41_serve.sh
```

### 4. Verify Tool-Calling, `130K` Needle, and Warm Prefix Cache
```bash
python3 recipes/verify_130k_probe.py \
  --base-url http://<MAC_LAN_IP>:8080 \
  --temperature 0.9 --top-p 1.0 --top-k 0
```

### 5. Wire Into Your Agent Harness
- Copy [`recipes/omp_models_hy41_sushi.yml`](recipes/omp_models_hy41_sushi.yml) into `~/.omp/agent/models.yml` (replace `<MAC_LAN_IP>`) and run the Planner with **`--thinking high`** (uncapped, compaction OFF).
- Pair with [`recipes/orchestrator_prompt_template.md`](recipes/orchestrator_prompt_template.md), [`recipes/packet_builder_template.md`](recipes/packet_builder_template.md), and [`recipes/packet_retry_guard.py`](recipes/packet_retry_guard.py) — plus the RTX 3090 Builder recipes in [`muse-glimmer-agentic-playbook`](https://github.com/egemen-candir/muse-glimmer-agentic-playbook).

---

## Reproduce the Charts

```bash
pip install matplotlib
python3 scripts/plot_charts.py
python3 scripts/render_hero_infographic.py
```

Generates [`assets/planner_walltime_and_full_loop.png`](assets/planner_walltime_and_full_loop.png), [`assets/reviewer_shootout_7models.png`](assets/reviewer_shootout_7models.png), and [`assets/local_planner_showdown_m5max.jpg`](assets/local_planner_showdown_m5max.jpg) directly from [`data/planner_benchmarks.csv`](data/planner_benchmarks.csv), [`data/full_loop_hybrid_benchmarks.csv`](data/full_loop_hybrid_benchmarks.csv), and [`data/reviewer_shootout_7models.csv`](data/reviewer_shootout_7models.csv).

---

## License

MIT — see [`LICENSE`](LICENSE).
