from .detector import detect_entities

def inspect_response(response: str) -> list[str]:
    """Flag likely PII in the model output; this is a warning, not a guarantee."""
    entities = detect_entities(response)
    return [
        f"Potential {item['entity_type']} detected in model response "
        f"(character span {item['start']}:{item['end']})."
        for item in entities
    ]
