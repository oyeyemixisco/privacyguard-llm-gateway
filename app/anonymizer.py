from collections import defaultdict
from .detector import detect_entities


def protect_text(text: str, mode: str = "replace"):
    entities = detect_entities(text)
    counters = defaultdict(int)
    mapping = {}
    output = text

    for entity in sorted(entities, key=lambda x: x["start"]):
        kind = entity["entity_type"]
        counters[kind] += 1
        token = f"[{kind}_{counters[kind]}]"

        entity["token"] = token
        mapping[token] = entity["text"]

    for entity in sorted(entities, key=lambda x: x["start"], reverse=True):
        replacement = (
            "[REDACTED]"
            if mode == "redact"
            else entity["token"]
        )

        output = (
            output[:entity["start"]]
            + replacement
            + output[entity["end"]:]
        )

    safe_entities = [
        {
            "entity_type": e["entity_type"],
            "start": e["start"],
            "end": e["end"],
            "score": e["score"],
        }
        for e in entities
    ]

    return output, safe_entities, mapping
