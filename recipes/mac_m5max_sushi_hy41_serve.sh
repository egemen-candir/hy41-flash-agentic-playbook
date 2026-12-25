#!/usr/bin/env bash
# Launch Tencent Hy4.1-Flash (ashe-wb/Hy4.1-Flash-Sushi-STQ-4bpw, 135.9 GiB) on Apple M5 Max (128 GB)
# using Sushi 2.0 (feat/hy41-flash) with:
#   - 512/512 routed experts 100% resident in Unified Memory (~85 GB active, ~43 GB free, 0 MB swap)
#   - 60.2 GiB sym_i8_row Engram tables streamed sparsely from the INTERNAL Mac NVMe SSD
#   - DFly2.1 speculative decoding (~3.7-4.3 tok/step, ~74-79 tok/s @ 165K-191K live context)
#   - 262,144 context window at kv8 (~248 MB KV per slot thanks to hybrid SSM/GDN architecture)
#
# IMPORTANT: Keep the model pack on the INTERNAL Macintosh HD NVMe (~/.sushi/models/...).
# Do NOT move Hy4.1-Flash weights onto an external USB/Thunderbolt drive while serving — the
# sparse Engram lookups read directly from disk on every token.
#
# Usage:
#   ./recipes/mac_m5max_sushi_hy41_serve.sh
#   MAX_CONCURRENT=2 ./recipes/mac_m5max_sushi_hy41_serve.sh   # for 2 parallel Ralph loops
set -euo pipefail

SUSHI_BIN="${SUSHI_BIN:-sushi}"
MODEL_ID="${MODEL_ID:-ashe-wb/Hy4.1-Flash-Sushi-STQ-4bpw}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8080}"
MEM_BUDGET_GB="${MEM_BUDGET_GB:-112}"
CTX_SIZE="${CTX_SIZE:-262144}"
KV_QUANT="${KV_QUANT:-8}"
PREFIX_CACHE_DISK="${PREFIX_CACHE_DISK:-40GB}"
MAX_CONCURRENT="${MAX_CONCURRENT:-1}"

exec "$SUSHI_BIN" serve \
  --model "$MODEL_ID" \
  --host "$HOST" \
  --port "$PORT" \
  --memory-budget-gb "$MEM_BUDGET_GB" \
  --ctx-size "$CTX_SIZE" \
  --kv-quant "$KV_QUANT" \
  --prefix-cache-disk "$PREFIX_CACHE_DISK" \
  --max-concurrent "$MAX_CONCURRENT"
