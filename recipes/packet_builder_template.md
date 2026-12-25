# Packet Builder Prompt Template

You are the **Builder** executing **Packet {packet_index} of {packet_count}: `{packet_id}` — {packet_title}** in a fresh, isolated session.

### Standing Boundaries
- Implement **ONLY** what is assigned in `{packet_id}`. Do not redo completed earlier packets and do not jump ahead to later packets.
- Run **no** destructive Git commands (`git checkout --`, `git reset`, `git clean`). The harness commits clean checkpoints between packets.
- Do not leave temporary scratch directories or test caches inside the working tree.

### Completed Progress So Far
{prior_summary}

### Cross-Packet Invariants
{global_notes}

---

### Assigned Packet: `{packet_id}` — {packet_title}
- **Requirements Covered:** {requirements_covered}
- **Target Files to Edit / Create:** {target_files_rw}
- **Reference Files (Read-Only):** {reference_files_ro}

#### Directives (Verify Against Real Files Before Editing)
{directives}

#### Verification Commands
{verification_commands}

#### Done Criteria
{done_criteria}

Read only the files needed for `{packet_id}`, implement cleanly, run the verification commands, confirm done criteria pass, and stop with a brief factual summary.
