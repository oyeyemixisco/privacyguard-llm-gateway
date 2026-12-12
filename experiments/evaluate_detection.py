"""Small reproducible detector evaluation using synthetic prompts and annotated spans.

This script evaluates entity-span detection against simple ground-truth annotations.
It is a starter benchmark, not a clinical/security certification.
"""
import json
from pathlib import Path
from app.detector import detect_entities

DATA = [
    ("Contact Alex at alex@example.com", [("EMAIL_ADDRESS", "alex@example.com")]),
    ("Host 10.0.0.8 is unreachable", [("IP_ADDRESS", "10.0.0.8")]),
    ("No personal data appears in this sentence", []),
    ("Write to maria@example.org", [("EMAIL_ADDRESS", "maria@example.org")]),
]

def main():
    tp = fp = fn = 0
    for text, expected in DATA:
        predicted = {(x["entity_type"], text[x["start"]:x["end"]]) for x in detect_entities(text)}
        gold = set(expected)
        tp += len(predicted & gold)
        fp += len(predicted - gold)
        fn += len(gold - predicted)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    print(json.dumps({"true_positive": tp, "false_positive": fp, "false_negative": fn,
                      "precision": round(precision, 4), "recall": round(recall, 4),
                      "f1": round(f1, 4)}, indent=2))

if __name__ == "__main__":
    main()
