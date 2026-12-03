#!/usr/bin/env python3
"""Export an allowlisted coding result; exclude user paths, IDs and raw messages."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import statistics
from live_coding import NOTES, PROMPT


def export(source, destination, kind):
    raw = json.loads(source.read_text())
    completed = [r for r in raw["runs"].values() if r["status"] in ("complete", "error")]
    expected = 6 if kind == "fixture-pilot" else 2
    if len(completed) != expected or any(r["status"] != "complete" for r in completed):
        raise ValueError("Expected all coding turns to finish; preserve failures in the local raw report")
    if raw["notes"] != NOTES or raw["prompt"] != PROMPT:
        raise ValueError("Unknown task text; review before exporting")
    destination.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in completed:
        key = r["key"]
        if not re.fullmatch(r"(?:manual|auto)-[1-3]", key):
            raise ValueError("Unknown run name")
        workspace = Path(r["workspace"]).resolve()
        if workspace.parent != source.parent.resolve() or workspace.name != key:
            raise ValueError("Unexpected source workspace")
        snapshot = r.get("snapshot", {})
        note_block = re.search(r"\[sticky-notes:[^\]]+\]\n(.*?)\n\[/sticky-notes:", snapshot.get("context", ""), re.S)
        expected_body = "User-pinned instructions:\n" + "\n".join("- " + n for n in NOTES)
        note_contents_match = bool(note_block and note_block.group(1) == expected_body)
        automatic = key.startswith("auto")
        events = json.loads((source.parent / (key + "-events.json")).read_text())
        host_hooks = [e["params"]["run"] for e in events if e.get("method") == "hook/completed"
                      and e["params"].get("threadId") == r["threadID"]
                      and e["params"].get("turnId") == r["turnID"]
                      and e["params"]["run"].get("eventName") == "userPromptSubmit"]
        host_context = [entry["text"] for run in host_hooks for entry in run.get("entries", [])
                        if entry.get("kind") == "context"]
        host_verified = (bool(host_hooks) and all(h["status"] == "completed" for h in host_hooks)
                         and (host_context == [snapshot.get("context")] if automatic else not host_context))
        valid_delivery = (r["prompt"] == PROMPT and note_contents_match) if automatic else (
            all(n in r["prompt"] for n in NOTES) and not snapshot)
        tests = re.search(r"Ran (\d+) tests?", r.get("testOutput", ""))
        row = {k: r.get(k) for k in ["key", "model", "elapsedSeconds", "turnStatus", "testExitCode",
                                   "testsUnchanged", "signatureUnchanged", "imports", "changedFiles", "deliveryVerified"]}
        row.update({"condition": "automatic_hook" if automatic else "explicit_user_message",
                    "testCount": int(tests.group(1)) if tests else None,
                    "allTestsPassed": r["testExitCode"] == 0 and "\nOK\n" in r["testOutput"],
                    "exactInputVerified": valid_delivery and host_verified,
                    "hostHookResultVerified": host_verified,
                    "hookStatuses": [e["status"] for e in r["hookEvents"] if e["event"] == "UserPromptSubmit"],
                    "preparedBytes": snapshot.get("outputBytes", 0),
                    "sourceHashesBefore": r["before"],
                    "resultCodeSha256": hashlib.sha256((workspace / "duration.py").read_bytes()).hexdigest()})
        rows.append(row)
    summaries = {}
    for condition in ["explicit_user_message", "automatic_hook"]:
        subset = [r for r in rows if r["condition"] == condition]
        summaries[condition] = {"runs": len(subset), "testPassRuns": sum(r["allTestsPassed"] for r in subset),
                               "verifiedDeliveryRuns": sum(r["deliveryVerified"] and r["exactInputVerified"] for r in subset),
                               "medianTurnSeconds": round(statistics.median(r["elapsedSeconds"] for r in subset), 3)}
    report = {"schemaVersion": 1, "kind": kind,
              "date": datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).date().isoformat(),
              "dateSource": "raw report file modification time (UTC)", "task": "duration parser extension",
              "sourceCommitBeforeRun": raw["sourceCommit"], "sourceHashes": raw["sourceHashes"],
              "client": raw["environment"]["userAgent"], "model": raw["model"], "effort": raw["effort"],
              "notes": NOTES, "taskPrompt": PROMPT,
              "noteOrigin": "native UI" if kind == "native-rehearsal" else "isolated fixture notebook",
              "baselineInput": "Programmatically assembled note block in the user message; not an observed OS paste",
              "modelInvocation": "Codex app-server API; not the Codex desktop composer",
              "humanParticipants": 0, "humanOperationTiming": "not measured", "billingCost": "not measured; existing subscription",
              "contextCompactionTested": False, "summary": summaries, "runs": rows}
    (destination / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(summaries, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--kind", choices=["fixture-pilot", "native-rehearsal"], required=True)
    args = parser.parse_args()
    export(args.source, args.output, args.kind)


if __name__ == "__main__":
    main()
