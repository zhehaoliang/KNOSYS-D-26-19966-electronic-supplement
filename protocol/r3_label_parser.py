"""Offline extraction of the frozen R3 strict JSON label parser."""
import json


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON key")
        result[key] = value
    return result


def parse_json_label(content, finish_reason):
    if finish_reason != "stop" or not isinstance(content, str) or not content.strip():
        return "ERROR"
    try:
        obj = json.loads(content, object_pairs_hook=_unique_object)
    except (ValueError, TypeError):
        return "ERROR"
    if not isinstance(obj, dict) or set(obj) != {"label"}:
        return "ERROR"
    return obj["label"] if type(obj["label"]) is str and obj["label"] in ("Valid", "Invalid") else "ERROR"
