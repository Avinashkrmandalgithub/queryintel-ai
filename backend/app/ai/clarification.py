
import re

from app.ai.context import load_glossary


METRIC_ALIASES = {
    "revenue": (
        "revenue",
        "sales revenue",
        "total revenue",
    ),
    "gross_profit": (
        "gross profit",
        "profit",
    ),
    "units_sold": (
        "units sold",
        "quantity sold",
        "sales volume",
        "units",
    ),
    "collected_amount": (
        "collected amount",
        "cash collected",
        "payment collections",
    ),
}


def normalize(value):
    value = value.casefold()

    value = re.sub(r"[_-]+", " ", value)

    return re.sub(r"\s+", " ", value).strip()


def contains_phrase(question, phrase):
    pattern = (
        r"\b"
        + re.escape(normalize(phrase))
        + r"\b"
    )

    return re.search(pattern, question) is not None


def has_explicit_metric(question, options):

    question = normalize(question)

    qualifiers = re.finditer(
        r"\b(?:measured by|based on|in terms of|by)\s+",
        question,
    )

    matched_metrics = set()

    for qualifier in qualifiers:

        remaining = question[qualifier.end():]

        for metric in options:

            aliases = METRIC_ALIASES.get(
                metric,
                (metric.replace("_", " "),),
            )

            if any(
                contains_phrase(remaining, alias)
                for alias in aliases
            ):
                matched_metrics.add(metric)

    # Exactly one explicit metric resolves ambiguity.
    # Multiple competing metrics still need clarification.
    return len(matched_metrics) == 1


def detect_ambiguity(question):

    normalized_question = normalize(question)

    glossary = load_glossary()

    for rule in glossary.get("ambiguity_rules", []):

        if rule.get("action") != "clarify":
            continue

        phrases = rule.get("phrases", [])

        if not any(
            contains_phrase(
                normalized_question,
                phrase,
            )
            for phrase in phrases
        ):
            continue

        options = rule.get("options", [])

        # Avoid unnecessary clarification when the user
        # has already specified a single business metric.
        if has_explicit_metric(question, options):
            continue

        return {
            "question": rule["question"],
            "options": options,
        }

    return None
