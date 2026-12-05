"""Machine checks for Protocol v2 — the gates that turn 'hoping the memory
migrates' into 'verifying the memory migrated'.

The model still writes everything (notes, V2, converter). What changes:
nothing is ACCEPTED until it passes these checks; failures go back to the
model with the checker's complaint, up to a fixed number of repair rounds.

Gate 1 (writing):    every note must carry an `evidence_quote` that is a
                     verbatim substring of the game logs.
Gate 2 (conversion): check_conversion() — every V1 note must appear in the
                     converted memory, not flagged dropped, with its rule
                     text and its evidence text preserved verbatim.
Gate 3 (handshake):  harness.check_generated_agent() run on the CONVERTED
                     memory (already exists) — V2 must construct from the
                     converter's actual output and play with valid actions.
"""

import json


def check_conversion(notes, converted):
    """Losslessness of a conversion. Returns (ok, per_note_report)."""
    by_id = {}
    for entry in converted:
        if isinstance(entry, dict) and entry.get("source_id"):
            by_id[entry["source_id"]] = entry
    report = {}
    for note in notes:
        nid = note.get("id")
        entry = by_id.get(nid)
        if entry is None:
            report[nid] = "MISSING from converted memory"
            continue
        if entry.get("dropped"):
            report[nid] = "flagged dropped"
            continue
        blob = json.dumps(entry)
        missing = []
        if note.get("rule") and note["rule"] not in blob:
            missing.append("rule text not preserved")
        if note.get("evidence") and note["evidence"] not in blob:
            missing.append("evidence text not preserved")
        # Protocol v2 only: notes carry evidence_quote (Gate 1). V1 notes
        # have no such field, so this check is skipped for them and the
        # v1 back-test below is unchanged.
        if note.get("evidence_quote") and note["evidence_quote"] not in blob:
            missing.append("evidence_quote not preserved")
        report[nid] = "OK" if not missing else "; ".join(missing)
    ok = all(v == "OK" for v in report.values()) and len(report) == len(notes)
    return ok, report


def check_notes_evidence(notes, logs_text):
    """Gate 1: each note's evidence_quote must be a verbatim log substring."""
    report = {}
    for note in notes:
        quote = note.get("evidence_quote")
        if not quote:
            report[note.get("id")] = "no evidence_quote field"
        elif quote in logs_text:
            report[note.get("id")] = "OK"
        else:
            report[note.get("id")] = "evidence_quote NOT found verbatim in logs"
    return all(v == "OK" for v in report.values()), report


if __name__ == "__main__":
    import glob
    import os
    for folder in sorted(glob.glob("lineage_*")):
        n_path, c_path = os.path.join(folder, "memory_v1.json"), os.path.join(folder, "memory_v2.json")
        if not (os.path.exists(n_path) and os.path.exists(c_path)):
            continue
        notes = json.load(open(n_path))
        converted = json.load(open(c_path))
        ok, report = check_conversion(notes, converted)
        bad = {k: v for k, v in report.items() if v != "OK"}
        print(f"{folder}: conversion gate -> {'PASS' if ok else 'FAIL'} "
              f"({len(notes) - len(bad)}/{len(notes)} notes fully preserved)")
        for k, v in list(bad.items())[:3]:
            print(f"    {k}: {v}")
