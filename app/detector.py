import re
from typing import Any

from presidio_analyzer import (
    AnalyzerEngine,
    EntityRecognizer,
    RecognizerResult,
)


class ContextualNameRecognizer(EntityRecognizer):
    """Detect names following explicit name-introduction phrases."""

    def __init__(self):
        super().__init__(
            supported_entities=["PERSON"],
            name="ContextualNameRecognizer",
            supported_language="en",
        )

    def load(self):
        pass

    def analyze(self, text, entities, nlp_artifacts=None):
        results = []

        name_pattern = (
            r"([A-Za-zÀ-ÖØ-öø-ÿ]"
            r"[A-Za-zÀ-ÖØ-öø-ÿ'-]*"
            r"(?:\s+[A-Za-zÀ-ÖØ-öø-ÿ]"
            r"[A-Za-zÀ-ÖØ-öø-ÿ'-]*){0,2})"
        )

        pattern = re.compile(
            r"\b(?:my name is|call me)\s+" + name_pattern +
            r"(?=\s*(?:[,.;!?]|$|\band\b))",
            re.IGNORECASE,
        )

        for match in pattern.finditer(text):
            start, end = match.span(1)

            results.append(
                RecognizerResult(
                    entity_type="PERSON",
                    start=start,
                    end=end,
                    score=0.90,
                )
            )

        return results


class ServerNameRecognizer(EntityRecognizer):
    """Detect server hostnames such as FINANCE-SRV-01."""

    def __init__(self):
        super().__init__(
            supported_entities=["SERVER_NAME"],
            name="ServerNameRecognizer",
            supported_language="en",
        )

    def load(self):
        pass

    def analyze(self, text, entities, nlp_artifacts=None):
        results = []

        pattern = re.compile(
            r"\b(?=[A-Z0-9-]*[A-Z])"
            r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\b",
            re.IGNORECASE,
        )

        for match in pattern.finditer(text):
            results.append(
                RecognizerResult(
                    entity_type="SERVER_NAME",
                    start=match.start(),
                    end=match.end(),
                    score=0.90,
                )
            )

        return results


# Initialise Presidio and register the custom recognizer.
try:
    _ANALYZER = AnalyzerEngine()

    _ANALYZER.registry.add_recognizer(
    ContextualNameRecognizer()
    )

    _ANALYZER.registry.add_recognizer(
        ServerNameRecognizer()
    )

except Exception as exc:
    print(f"Presidio initialization failed: {exc}")
    _ANALYZER = None


# Regex fallback for structured sensitive information.
FALLBACKS = [
    (
        "EMAIL_ADDRESS",
        re.compile(
            r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
            re.I,
        ),
    ),
    (
        "IP_ADDRESS",
        re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"),
    ),
    (
        "PHONE_NUMBER",
        re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)"),
    ),
]


def detect_entities(text: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []

    if _ANALYZER is not None:
        try:
            results = _ANALYZER.analyze(
                text=text,
                language="en",
                entities=[
                    "PERSON",
                    "EMAIL_ADDRESS",
                    "PHONE_NUMBER",
                    "IP_ADDRESS",
                    "CREDIT_CARD",
                    "IBAN_CODE",
                    "US_SSN",
                    "LOCATION",
                    "URL",
                    "DATE_TIME",
                    "SERVER_NAME",
                ],
            )

            for item in results:
                found.append({
                    "entity_type": item.entity_type,
                    "start": item.start,
                    "end": item.end,
                    "score": round(float(item.score), 3),
                    "text": text[item.start:item.end],
                })

        except Exception as exc:
            print(f"Presidio analysis failed: {exc}")
            found = []

    # Regex fallback supplements recognizers and avoids duplicates.
    for entity_type, pattern in FALLBACKS:
        for match in pattern.finditer(text):
            candidate = (
                entity_type,
                match.start(),
                match.end(),
            )

            if not any(
                (
                    x["entity_type"],
                    x["start"],
                    x["end"],
                ) == candidate
                for x in found
            ):
                found.append({
                    "entity_type": entity_type,
                    "start": match.start(),
                    "end": match.end(),
                    "score": 0.75,
                    "text": match.group(0),
                })

    # Prefer longest spans where overlapping recognizers
    # identify the same text.
    found.sort(
        key=lambda x: (
            x["start"],
            -(x["end"] - x["start"]),
        )
    )

    deduped = []

    for item in found:
        if not any(
            item["start"] < old["end"]
            and item["end"] > old["start"]
            for old in deduped
        ):
            deduped.append(item)

    return deduped
