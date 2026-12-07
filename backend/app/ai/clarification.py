import re

from app.ai.context import load_glossary


def normalize(text: str) -> str:

    text = re.sub(
        r"[_-]+",
        " ",
        text.casefold()
    )

    return " ".join(text.split())


def contains_phrase(text: str, phrase: str) -> bool:

    pattern = (
        r"\b"
        + re.escape(normalize(phrase))
        + r"\b"
    )

    return bool(
        re.search(pattern, normalize(text))
    )


def detect_ambiguity(question: str):

    glossary = load_glossary()

    for rule in glossary["ambiguity_rules"]:

        if rule["action"] != "clarify":
            continue

        matched = any(
            contains_phrase(question, phrase)
            for phrase in rule["phrases"]
        )

        if not matched:
            continue

        return {
            "question": rule["question"],
            "options": rule["options"],
        }

    return None
