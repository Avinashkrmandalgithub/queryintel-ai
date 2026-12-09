import pytest

from app.ai.clarification import detect_ambiguity


@pytest.mark.parametrize(
    "question,expected_options",
    [
        (
            "Which is our best-performing product?",
            {"revenue", "gross_profit", "units_sold"},
        ),
        (
            "Show the top performing products",
            {"revenue", "gross_profit", "units_sold"},
        ),
        (
            "How much did we make?",
            {"revenue", "gross_profit", "collected_amount"},
        ),
    ],
)
def test_ambiguous_questions(question, expected_options):
    result = detect_ambiguity(question)

    assert result is not None
    assert result["question"]
    assert set(result["options"]) == expected_options


@pytest.mark.parametrize(
    "question",
    [
        "What is our total revenue?",
        "Show total gross profit",
        "How many orders were completed?",
        "Show the best selling product",
        "Show monthly revenue for November 2026",
        "What is our cancellation rate?",
    ],
)
def test_unambiguous_questions(question):
    assert detect_ambiguity(question) is None


def test_case_insensitive_detection():
    result = detect_ambiguity(
        "WHICH IS OUR BEST-PERFORMING PRODUCT?"
    )

    assert result is not None


def test_explicit_metric_does_not_need_clarification():
    result = detect_ambiguity(
        "Show the best performing product by revenue"
    )

    assert result is None

@pytest.mark.parametrize(
    "question",
    [
        "Show the best performing product by gross profit",
        "Show top performing products by units sold",
        "Show the best product based on revenue",
        "Show best-performing products measured by revenue",
        "Show the best product in terms of gross profit",
        "SHOW THE BEST PRODUCT BY REVENUE",
    ],
)
def test_explicit_metric_variations(question):
    assert detect_ambiguity(question) is None


@pytest.mark.parametrize(
    "question",
    [
        "Show the best performing product",
        "Show the best performing product by revenue or gross profit",
        "Show the best product by revenue or units sold",
        "Which is the top performing product?",
    ],
)
def test_unresolved_metric_ambiguity(question):
    assert detect_ambiguity(question) is not None
