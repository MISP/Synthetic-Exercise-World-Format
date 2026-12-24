"""Check the evidence and directed Analyst Data links in a NACRE-04 worked event export."""

import argparse
import json
from pathlib import Path


WORKED = Path(__file__).with_name("nacre-04-worked.json")
FIELDS = {
    "Attribute": ("value", "type"),
    "Note": ("object_type", "object_uuid", "note"),
    "Opinion": ("object_type", "object_uuid", "opinion", "comment"),
    "Relationship": ("object_type", "object_uuid", "relationship_type",
                     "related_object_type", "related_object_uuid"),
}


def records(data):
    """MISP can include Analyst Data under its subject or at event level."""
    if isinstance(data, list):
        for item in data:
            yield from records(item)
    elif isinstance(data, dict):
        for key, value in data.items():
            if key in FIELDS:
                for record in value if isinstance(value, list) else [value]:
                    if isinstance(record, dict) and record.get("uuid"):
                        yield key, record
            yield from records(value)


def check(export):
    expected = json.loads(WORKED.read_text(encoding="utf-8"))["Event"]
    events = export.get("response", export) if isinstance(export, dict) else export
    if isinstance(events, list):
        if len(events) != 1:
            yield "Export just the worked event."
            return
        events = events[0]
    if not isinstance(events, dict):
        yield "Expected MISP Event JSON."
        return
    event = events.get("Event", events)
    if not isinstance(event, dict) or event.get("uuid") != expected["uuid"]:
        yield "Expected the worked event UUID. Check the event ID filter."
        return

    found = {}
    for kind, record in records(event):
        found.setdefault((kind, record["uuid"]), []).append(record)
    for kind, record in records(expected):
        key = kind, record["uuid"]
        if key not in found:
            yield f"Missing {kind} {key[1]}"
            continue
        for field in FIELDS[kind]:
            if any(str(item.get(field)) != str(record[field]) for item in found[key]):
                yield f"{kind} {key[1]}: check {field} (expected {record[field]})"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    errors = list(check(json.loads(args.export.read_text(encoding="utf-8"))))
    if errors:
        raise SystemExit("\n".join(errors))
    print("Found the expected 12 Attributes, 3 Notes, 1 Opinion and 14 directed Relationships.")
