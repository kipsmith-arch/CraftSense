#!/usr/bin/env python3
"""Check a CraftSense decision log (JSONL) against the v1 schema.

With --graph, also check that each event's joint, titles, indicators, and
chosen action come from that decision-graph.md. Does not re-evaluate region
expressions.

Usage:
  python craft-sense/scripts/check_decision_log.py path/to/decision-log.jsonl
  python craft-sense/scripts/check_decision_log.py path/to/decision-log.jsonl --graph path/to/decision-graph.md
  python craft-sense/scripts/check_decision_log.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import render_decision_graph

SCHEMA = "craftsense.decision-log/v1"
TOP_KEYS = (
    "schema",
    "case_id",
    "seq",
    "terminal",
    "judge",
    "joint_id",
    "trigger",
    "decision",
    "indicators",
    "region",
    "options",
    "chosen",
    "reason",
    "evidence",
)
NODE_KEYS = ("id", "title")
ACTION_KEYS = ("when", "title", "next")
MAX_TEXT = 400


def canon(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def load_graph(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    raw = render_decision_graph._extract_yaml_block(text)
    return render_decision_graph._load_and_check_yaml(raw)


def load_events(path: Path) -> list[dict]:
    text = path.read_text(encoding="utf-8")
    if text == "":
        return []
    events: list[dict] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if line.strip() == "":
            raise SystemExit(f"{path}:{lineno}: blank line")
        try:
            obj = json.loads(line)
        except json.JSONDecodeError as e:
            raise SystemExit(f"{path}:{lineno}: {e}") from e
        if not isinstance(obj, dict):
            raise SystemExit(f"{path}:{lineno}: event must be a JSON object")
        errors = validate_event(obj)
        if errors:
            raise SystemExit(f"{path}:{lineno}: " + "; ".join(errors))
        events.append(obj)
    errors = validate_paths(events)
    if errors:
        raise SystemExit(f"{path}: " + "; ".join(errors))
    return events


def validate_event(obj: dict) -> list[str]:
    errors: list[str] = []
    extra = set(obj) - set(TOP_KEYS)
    missing = [key for key in TOP_KEYS if key not in obj]
    if extra:
        errors.append(f"unknown keys {sorted(extra)}")
    if missing:
        errors.append(f"missing keys {missing}")
        return errors
    if obj["schema"] != SCHEMA:
        errors.append(f"schema must be {SCHEMA}")
    if not isinstance(obj["case_id"], str) or obj["case_id"].strip() == "":
        errors.append("case_id must be a non-empty string")
    if not isinstance(obj["seq"], int) or isinstance(obj["seq"], bool) or obj["seq"] < 1:
        errors.append("seq must be an integer >= 1")
    if not isinstance(obj["terminal"], bool):
        errors.append("terminal must be a boolean")
    if obj["judge"] not in ("subagent", "main"):
        errors.append("judge must be subagent or main")
    if not isinstance(obj["joint_id"], str) or obj["joint_id"].strip() == "":
        errors.append("joint_id must be a non-empty string")
    errors.extend(_node(obj["trigger"], "trigger"))
    errors.extend(_node(obj["decision"], "decision"))
    errors.extend(_indicators(obj["indicators"]))
    errors.extend(_region(obj["region"]))
    errors.extend(_actions(obj["options"], "options"))
    if obj["region"] is None:
        if obj["chosen"] is not None:
            errors.append("chosen must be null when region is null")
        if obj["terminal"] is not True:
            errors.append("terminal must be true when region is null")
    else:
        errors.extend(_action(obj["chosen"], "chosen"))
        if isinstance(obj["chosen"], dict):
            titles = [
                item.get("title")
                for item in obj["options"]
                if isinstance(item, dict)
            ]
            if obj["chosen"].get("title") not in titles:
                errors.append("chosen.title is not in options")
    if not isinstance(obj["reason"], str) or obj["reason"].strip() == "":
        errors.append("reason must be a non-empty string")
    elif len(obj["reason"]) > MAX_TEXT:
        errors.append(f"reason longer than {MAX_TEXT}")
    if not isinstance(obj["evidence"], list):
        errors.append("evidence must be an array")
    else:
        for i, item in enumerate(obj["evidence"]):
            if not isinstance(item, str):
                errors.append(f"evidence[{i}] must be a string")
            elif len(item) > MAX_TEXT:
                errors.append(f"evidence[{i}] longer than {MAX_TEXT}")
    return errors


def validate_paths(events: list[dict]) -> list[str]:
    errors: list[str] = []
    by_case: dict[str, list[dict]] = {}
    for event in events:
        by_case.setdefault(event["case_id"], []).append(event)
    for case_id, group in by_case.items():
        group.sort(key=lambda item: item["seq"])
        seqs = [item["seq"] for item in group]
        if seqs != list(range(1, len(group) + 1)):
            errors.append(f"{case_id}: seq must be 1..{len(group)} without gaps or duplicates")
        for index, event in enumerate(group):
            last = index == len(group) - 1
            if event["terminal"] != last:
                errors.append(f"{case_id}: seq {event['seq']} terminal must be {str(last).lower()}")
            if event["chosen"] is None:
                if not last:
                    errors.append(f"{case_id}: null chosen must be the last event")
                continue
            nxt = event["chosen"]["next"]
            if last:
                if nxt is not None:
                    errors.append(f"{case_id}: last chosen.next must be null")
            else:
                if nxt != group[index + 1]["joint_id"]:
                    errors.append(
                        f"{case_id}: seq {event['seq']} chosen.next must equal the next joint_id"
                    )
    return errors


def validate_graph(events: list[dict], graph: dict) -> list[str]:
    errors: list[str] = []
    joints: dict = graph["joints"]
    for index, event in enumerate(events, start=1):
        where = f"event {index} ({event.get('case_id')} seq {event.get('seq')})"
        joint = joints.get(event["joint_id"])
        if joint is None:
            errors.append(f"{where}: unknown joint_id {event['joint_id']!r}")
            continue
        errors.extend(_match_node(event["trigger"], joint["trigger"], f"{where} trigger"))
        errors.extend(_match_node(event["decision"], joint["decision"], f"{where} decision"))
        expected_keys = set(joint["indicators"])
        got_keys = set(event["indicators"])
        if got_keys != expected_keys:
            errors.append(
                f"{where}: indicator keys must be {sorted(expected_keys)}, got {sorted(got_keys)}"
            )
        for key, spec in joint["indicators"].items():
            if key not in event["indicators"]:
                continue
            message = _indicator_value(spec, key, event["indicators"][key])
            if message:
                errors.append(f"{where}: {message}")
        graph_actions = [_action_record(action) for action in joint["actions"]]
        if event["options"] != graph_actions:
            errors.append(f"{where}: options must list that joint's actions in order")
        if event["region"] is None:
            continue
        region = joint["regions"].get(event["region"]["id"])
        if region is None:
            errors.append(f"{where}: unknown region {event['region']['id']!r}")
        elif event["region"]["title"] != region.get("title"):
            errors.append(f"{where}: region title does not match the graph")
        chosen = event["chosen"]
        matched = [
            action
            for action in joint["actions"]
            if canon(action.get("when")) == canon(chosen["when"])
            and action.get("title") == chosen["title"]
            and action.get("next") == chosen["next"]
        ]
        if not matched:
            errors.append(f"{where}: chosen is not an action on this joint")
    return errors


def _node(value: Any, name: str) -> list[str]:
    if not isinstance(value, dict) or set(value) != set(NODE_KEYS):
        return [f"{name} must be an object with id and title"]
    if not isinstance(value["id"], str) or value["id"].strip() == "":
        return [f"{name}.id must be a non-empty string"]
    if not isinstance(value["title"], str) or value["title"].strip() == "":
        return [f"{name}.title must be a non-empty string"]
    return []


def _match_node(got: dict, expected: dict, name: str) -> list[str]:
    errors = []
    if got.get("id") != expected.get("id"):
        errors.append(f"{name}.id does not match the graph")
    if got.get("title") != expected.get("title"):
        errors.append(f"{name}.title does not match the graph")
    return errors


def _indicators(value: Any) -> list[str]:
    if not isinstance(value, dict):
        return ["indicators must be an object"]
    errors = []
    for key, item in value.items():
        if not isinstance(key, str):
            errors.append("indicator keys must be strings")
        elif isinstance(item, (dict, list)):
            errors.append(f"indicator {key} must be a scalar or null")
    return errors


def _region(value: Any) -> list[str]:
    if value is None:
        return []
    return _node(value, "region")


def _actions(value: Any, name: str) -> list[str]:
    if not isinstance(value, list) or not value:
        return [f"{name} must be a non-empty array"]
    errors = []
    for i, item in enumerate(value):
        errors.extend(_action(item, f"{name}[{i}]"))
    return errors


def _action(value: Any, name: str) -> list[str]:
    if not isinstance(value, dict) or set(value) != set(ACTION_KEYS):
        return [f"{name} must be an object with when, title, next"]
    if not isinstance(value["title"], str) or value["title"].strip() == "":
        return [f"{name}.title must be a non-empty string"]
    if value["next"] is not None and not isinstance(value["next"], str):
        return [f"{name}.next must be a string or null"]
    if not _when_ok(value["when"]):
        return [f"{name}.when must be a string, number, bool, null, array, or object"]
    return []


def _when_ok(value: Any) -> bool:
    if value is None or isinstance(value, (str, int, float, bool)):
        return True
    if isinstance(value, list):
        return all(_when_ok(item) for item in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _when_ok(item) for key, item in value.items())
    return False


def _action_record(action: dict) -> dict:
    return {"when": action.get("when"), "title": action.get("title"), "next": action.get("next")}


def _indicator_value(spec: dict, key: str, value: Any) -> str | None:
    if value is None:
        return None
    typ = spec.get("type")
    if typ == "bool":
        if not isinstance(value, bool):
            return f"indicator {key} expected bool"
    elif typ == "float":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return f"indicator {key} expected number"
    elif typ == "enum":
        allowed = spec.get("values") or []
        if not isinstance(value, str) or value not in allowed:
            return f"indicator {key} must be one of {allowed}"
    return None


def check_file(path: Path, graph_path: Path | None) -> None:
    events = load_events(path)
    if graph_path is not None:
        errors = validate_graph(events, load_graph(graph_path))
        if errors:
            raise SystemExit(f"{path}: " + "; ".join(errors))
    print(f"ok: {len(events)} events")


def self_test() -> None:
    root = Path(__file__).resolve().parents[1]
    example = root / "examples" / "decision-log.jsonl"
    graph = root / "examples" / "decision-graph.md"
    check_file(example, graph)

    broken = {
        "schema": SCHEMA,
        "case_id": "x",
        "seq": 1,
        "terminal": True,
        "judge": "main",
        "joint_id": "j",
        "trigger": {"id": "t", "title": "触发"},
        "decision": {"id": "d", "title": "决策"},
        "indicators": {},
        "region": None,
        "options": [{"when": "R", "title": "停", "next": None}],
        "chosen": {"when": "R", "title": "停", "next": None},
        "reason": "不该有动作",
        "evidence": [],
    }
    found = validate_event(broken)
    if not any("chosen must be null" in item for item in found):
        raise SystemExit("self-test: unmatched region must reject a chosen action")

    gap = validate_paths(
        [
            {**_minimal(), "seq": 1, "terminal": False, "chosen": {"when": "R", "title": "继续", "next": "j2"}},
            {**_minimal(), "case_id": "x", "seq": 3, "terminal": True, "joint_id": "j2", "chosen": {"when": "R", "title": "停", "next": None}},
        ]
    )
    if not any("seq must be" in item for item in gap):
        raise SystemExit("self-test: seq gap must fail")
    print("self-test OK")


def _minimal() -> dict:
    return {
        "schema": SCHEMA,
        "case_id": "x",
        "seq": 1,
        "terminal": True,
        "judge": "main",
        "joint_id": "j",
        "trigger": {"id": "t", "title": "触发"},
        "decision": {"id": "d", "title": "决策"},
        "indicators": {"p": 1},
        "region": {"id": "R", "title": "高"},
        "options": [{"when": "R", "title": "继续", "next": "j2"}],
        "chosen": {"when": "R", "title": "继续", "next": "j2"},
        "reason": "继续",
        "evidence": [],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", type=Path, nargs="?", help="decision-log.jsonl to check")
    ap.add_argument("--graph", type=Path, help="decision-graph.md this log must follow")
    ap.add_argument("--self-test", action="store_true", help="check the bundled example and negative cases")
    args = ap.parse_args()

    if args.self_test:
        self_test()
        if not args.path:
            return
    if not args.path:
        ap.error("path is required unless --self-test")
    check_file(args.path, args.graph)


if __name__ == "__main__":
    main()
