from news_automator.models import Article
from news_automator.pipeline.runner import evaluate_article


def test_evaluate_article_matches_usd_fed():
    a = Article(
        source="x",
        url="https://example.com",
        title="Fed signals rate cut as inflation cools",
        body="The Fed discussed interest rate policy.",
        published_at=None,
    )
    res = evaluate_article(
        a,
        global_keywords=["interest rate", "inflation"],
        currency_keywords={"USD": ["fed"]},
    )
    assert res.matched is True
    assert "USD" in res.currencies