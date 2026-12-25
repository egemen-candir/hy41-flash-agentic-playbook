#!/usr/bin/env python3
"""Deterministic packet completion & tool-call leak retry guard.

Catches silent early exits from local inference engines (such as raw tool-call XML
leaked into assistant text with tools=0, stopReason=length truncation, or zero-diff exits)
so an orchestrated runner can cleanly retry the packet once.

Commands:
  snapshot <worktree>
      Prints a SHA-256 fingerprint of `git status` + `git diff` + untracked file bytes.

  check <stdout.jsonl> <exit_code> <worktree> <pre_snapshot> <plan.json> <packet_idx_1based>
      Exits 0 (OK) if the packet completed cleanly.
      Exits 10 (RETRY) with a short diagnostic reason if retry is required.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def wt_snapshot(wt: Path) -> str:
    h = hashlib.sha256()
    status = subprocess.check_output(
        ["git", "-C", str(wt), "status", "--porcelain", "--untracked-files=all"],
        text=True,
        timeout=15,
    )
    h.update(status.encode("utf-8", errors="replace"))
    h.update(b"\x00")
    diff = subprocess.check_output(["git", "-C", str(wt), "diff", "--no-ext-diff"], timeout=15)
    h.update(diff)
    h.update(b"\x00")
    for ln in status.splitlines():
        if ln.startswith("?? "):
            rel = ln[3:].strip().strip('"')
            p = wt / rel
            if p.is_file():
                h.update(rel.encode("utf-8", errors="replace"))
                h.update(b":")
                h.update(p.read_bytes())
                h.update(b"\x00")
    return h.hexdigest()


def inspect_stdout(jsonl_path: Path) -> dict:
    reps = 0
    last_sr = ""
    last_tools = 0
    last_txt = ""
    any_edits = 0
    if jsonl_path.exists():
        for ln in jsonl_path.read_text(errors="ignore").splitlines():
            if not ln.strip():
                continue
            try:
                obj = json.loads(ln)
            except Exception:
                continue
            if obj.get("type") == "message_end":
                msg = obj.get("message") or {}
                if msg.get("role") == "assistant":
                    reps += 1
                    last_sr = str(msg.get("stopReason") or "")
                    tools = 0
                    txt_parts = []
                    for c in (msg.get("content") or []):
                        if not isinstance(c, dict):
                            continue
                        if c.get("type") == "toolCall":
                            tools += 1
                            if c.get("name") in ("edit", "write"):
                                any_edits += 1
                        elif c.get("type") == "text":
                            txt_parts.append(str(c.get("text") or ""))
                    last_tools = tools
                    last_txt = "\n".join(txt_parts)
    return {
        "reps": reps,
        "last_sr": last_sr,
        "last_tools": last_tools,
        "last_txt": last_txt,
        "any_edits": any_edits,
    }


def main():
    if len(sys.argv) < 3:
        print("Usage: packet_retry_guard.py {snapshot <wt>|check <jsonl> <rc> <wt> <pre_snap> <plan.json> <pidx>}")
        sys.exit(2)
    cmd = sys.argv[1]
    if cmd == "snapshot":
        print(wt_snapshot(Path(sys.argv[2])))
        return
    if cmd != "check" or len(sys.argv) < 8:
        sys.exit(2)

    jsonl = Path(sys.argv[2])
    rc = int(sys.argv[3])
    wt = Path(sys.argv[4])
    pre_snap = sys.argv[5]
    plan = json.loads(Path(sys.argv[6]).read_text())
    pidx = int(sys.argv[7])
    pkt = plan["packets"][pidx - 1]
    targets = pkt.get("target_files_rw") or []

    info = inspect_stdout(jsonl)
    post_snap = wt_snapshot(wt)
    changed = int(post_snap != pre_snap)
    missing = sum(1 for t in targets if not (wt / t).exists())

    reasons = []
    if rc != 0:
        reasons.append(f"nonzero_exit_{rc}")
    if info["reps"] == 0:
        reasons.append("zero_replies")
    if info["last_sr"] == "length":
        reasons.append("truncated_length")
    if info["last_tools"] == 0 and any(tok in info["last_txt"] for tok in ("<tool_call>", "[TOOL_CALLS]", "<|start|>assistant to=")):
        reasons.append("tool_call_leak")
    if targets and not changed:
        reasons.append("zero_diff")
    if missing > 0:
        reasons.append(f"missing_targets_{missing}")

    if reasons:
        print(f"RETRY: {'; '.join(reasons)}")
        sys.exit(10)
    print(f"OK: reps={info['reps']} edits={info['any_edits']} changed={changed} missing_targets={missing}")


if __name__ == "__main__":
    main()
