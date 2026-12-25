#!/usr/bin/env python3
"""130K-context needle, OpenAI tool-calling, prefix-cache, and reasoning-effort probe
for Meta Muse-Glimmer-1.5-30B on either Strata (:18000, T=0) or llama.cpp (:8080, T=1.0).

Usage:
  python3 recipes/verify_130k_probe.py --base-url http://127.0.0.1:18000 --temperature 0
  python3 recipes/verify_130k_probe.py --base-url http://127.0.0.1:8080 --temperature 1.0 --top-p 0.95 --top-k 64
"""
import argparse
import json
import subprocess
import threading
import time
import urllib.error
import urllib.request

LEAK_PATTERNS = [
    "<think>", "</think>", "[THINK]", "[/THINK]",
    "[TOOL_CALLS]", "[ARGS]", "<tool_call>", "</tool_call>",
    "<|start|>", "<|message|>", "<|eom|>",
]

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_gpu_status",
            "description": "Query GPU temperature, memory usage, and active workload for a cluster host.",
            "parameters": {
                "type": "object",
                "properties": {
                    "host": {"type": "string"},
                    "gpu_index": {"type": "integer"},
                },
                "required": ["host", "gpu_index"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "submit_audit_needle",
            "description": "Submit the exact verified audit needle extracted from the cluster ledger.",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket_id": {"type": "string"},
                    "auth_code": {"type": "string"},
                    "datacenter": {"type": "string"},
                },
                "required": ["ticket_id", "auth_code", "datacenter"],
            },
        },
    },
]


def get_json(base: str, path: str):
    with urllib.request.urlopen(f"{base}{path}", timeout=30) as r:
        return r.status, json.loads(r.read().decode())


def get_vram_mib():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used,temperature.gpu", "--format=csv,noheader,nounits"],
            text=True,
        ).strip().splitlines()[0]
        m, t = [int(x.strip()) for x in out.split(",")]
        return m, t
    except Exception:
        return 0, 0


def build_ledger(n_entries: int, needle_idx: int, tag: str) -> str:
    lines = [
        f"SYSTEM LEDGER ({tag}): Distributed GPU Cluster Telemetry Snapshot.",
        "Inspect all entries carefully before invoking any tool.\n",
    ]
    services = ["billing-ledger", "auth-gateway", "mesh-router", "ingest-pipeline", "search-index", "kv-coordinator"]
    regions = ["us-east-1", "us-west-2", "eu-central-1", "ap-northeast-1", "eu-west-2"]
    states = ["nominal", "degraded-p99", "rebalancing", "compacting", "verifying-quorum"]
    for i in range(n_entries):
        epoch = 1771000000 + i * 61
        if i == needle_idx:
            lines.append(
                f"[ENTRY {i:05d}] ts={epoch} svc=sentinel reg=eu-west-3 status=CRITICAL-AUDIT-NEEDLE "
                f"ticket_id=TKT-95007 auth_code=GLIMMER-5120-NOVA datacenter=PARIS-DC5 "
                f"note='Escalation verified; call submit_audit_needle directly with these exact fields.'"
            )
        else:
            lines.append(
                f"[ENTRY {i:05d}] ts={epoch} svc={services[i % len(services)]}-{i % 97:02d} "
                f"reg={regions[(i * 7 + 3) % len(regions)]} status={states[(i * 11 + 5) % len(states)]} "
                f"p99_ms={10.7 + ((i * 31) % 181) * 0.17:.2f} shard_rev={70000 + i}"
            )
    return "\n".join(lines)


def stream_chat(base: str, payload: dict, label: str, timeout: int = 1200):
    v0, _ = get_vram_mib()
    peak = v0
    stop = threading.Event()

    def _poll():
        nonlocal peak
        while not stop.wait(0.5):
            vm, _ = get_vram_mib()
            if vm > peak:
                peak = vm

    th = threading.Thread(target=_poll, daemon=True)
    th.start()

    req = urllib.request.Request(
        f"{base}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    t0 = time.perf_counter()
    first_t = None
    content_parts, reasoning_parts = [], []
    tool_calls_acc = {}
    usage, timings, finish = None, None, None
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            for raw in resp:
                line = raw.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                ds = line[5:].strip()
                if ds == "[DONE]":
                    break
                chunk = json.loads(ds)
                if chunk.get("usage"):
                    usage = chunk["usage"]
                if chunk.get("timings"):
                    timings = chunk["timings"]
                choices = chunk.get("choices") or []
                if not choices:
                    continue
                c0 = choices[0]
                if c0.get("finish_reason"):
                    finish = c0["finish_reason"]
                delta = c0.get("delta") or {}
                rc = delta.get("reasoning_content") or delta.get("reasoning")
                cc = delta.get("content")
                tcs = delta.get("tool_calls")
                if (rc or cc or tcs) and first_t is None:
                    first_t = time.perf_counter()
                if rc:
                    reasoning_parts.append(rc)
                if cc:
                    content_parts.append(cc)
                if tcs:
                    for tc in tcs:
                        idx = tc.get("index", 0)
                        e = tool_calls_acc.setdefault(idx, {"id": "", "type": "function", "function": {"name": "", "arguments": ""}})
                        if tc.get("id"):
                            e["id"] = tc["id"]
                        fn = tc.get("function") or {}
                        if fn.get("name"):
                            e["function"]["name"] += fn["name"]
                        if fn.get("arguments"):
                            e["function"]["arguments"] += fn["arguments"]
    finally:
        t1 = time.perf_counter()
        stop.set()
        th.join(timeout=2.0)

    ttft = (first_t - t0) if first_t else (t1 - t0)
    dec_s = max((t1 - first_t) if first_t else 0.0, 1e-6)
    content = "".join(content_parts)
    tools = [tool_calls_acc[k] for k in sorted(tool_calls_acc)]
    leaks = [p for p in LEAK_PATTERNS if p in content]
    p_tok = (usage or {}).get("prompt_tokens", 0)
    o_tok = (usage or {}).get("completion_tokens", 0)
    c_tok = ((usage or {}).get("prompt_tokens_details") or {}).get("cached_tokens", 0) or (timings or {}).get("cache_n", 0) or (timings or {}).get("cached_tokens", 0)
    srv_dec = (timings or {}).get("tok_s") or (timings or {}).get("predicted_per_second")
    print(
        f"[{label}] p={p_tok} (cached={c_tok}) o={o_tok} TTFT={ttft:.2f}s "
        f"dec={max(o_tok - 1, 1) / dec_s:.1f} (srv={srv_dec}) tok/s "
        f"fin={finish} tools={len(tools)} leaks={leaks} peakVRAM={peak}MiB",
        flush=True,
    )
    return {"prompt_tokens": p_tok, "cached_tokens": c_tok, "completion_tokens": o_tok, "tool_calls": tools, "content": content, "leaks": leaks}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://127.0.0.1:18000")
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top-p", type=float, default=None)
    ap.add_argument("--top-k", type=int, default=None)
    ap.add_argument("--target-tokens", type=int, default=129000)
    args = ap.parse_args()

    _, models = get_json(args.base_url, "/v1/models")
    model_id = models["data"][0]["id"]
    print(f"Connected to {args.base_url} | model={model_id}", flush=True)

    def make_payload(messages, tools=None, max_tokens=16384, effort="high"):
        p = {
            "model": model_id,
            "messages": messages,
            "stream": True,
            "stream_options": {"include_usage": True},
            "temperature": args.temperature,
            "reasoning_effort": effort,
            "max_tokens": max_tokens,
        }
        if args.top_p is not None:
            p["top_p"] = args.top_p
        if args.top_k is not None:
            p["top_k"] = args.top_k
        if tools is not None:
            p["tools"] = tools
        return p

    sys_msg = {"role": "system", "content": "You are a precise systems assistant. Call provided tools directly when requested."}
    tag = f"PROBE-{int(time.time())}"

    # 1. Short tool call
    u1 = {"role": "user", "content": f"[{tag}] Call get_gpu_status for host 10.0.0.2 and gpu_index 0."}
    stream_chat(args.base_url, make_payload([sys_msg, u1], tools=TOOLS), "1a_short_tool")

    # 2. Calibrate 200 entries -> ~129K cold needle + warm resume
    cal = stream_chat(args.base_url, make_payload([sys_msg, {"role": "user", "content": build_ledger(200, 100, tag)}], max_tokens=2, effort="low"), "cal_200")
    tpe = max((cal["prompt_tokens"] - 100) / 200.0, 20.0)
    n_entries = int(args.target_tokens / tpe)
    doc = build_ledger(n_entries, n_entries // 2, tag)
    u2 = {"role": "user", "content": f"{doc}\n\nFind CRITICAL-AUDIT-NEEDLE and call submit_audit_needle with exact ticket_id, auth_code, datacenter."}
    r2a = stream_chat(args.base_url, make_payload([sys_msg, u2], tools=TOOLS), "2a_130k_cold_needle")
    if r2a["tool_calls"]:
        tc = r2a["tool_calls"][0]
        print("  Needle args:", tc["function"]["arguments"], flush=True)
        msgs_2b = [
            sys_msg, u2,
            {"role": "assistant", "content": None, "tool_calls": [tc]},
            {"role": "tool", "tool_call_id": tc["id"] or "call_0", "name": tc["function"]["name"], "content": json.dumps({"accepted": True, "receipt": "RCPT-OK"})},
            {"role": "user", "content": "Confirm the receipt ID and datacenter in one sentence without calling tools."},
        ]
        stream_chat(args.base_url, make_payload(msgs_2b, tools=TOOLS), "2b_130k_warm_resume")


if __name__ == "__main__":
    main()
