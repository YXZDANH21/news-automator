from news_automator.store.db import Store
from news_automator.models import Article
from news_automator.pipeline.runner import evaluate_article
from pathlib import Path


def test_store_dedupe(tmp_path):
    dbp = tmp_path / "t.sqlite3"
    s = Store(str(dbp))
    schema = Path(__file__).resolve().parents[1].joinpath("src/news_automator/store/schema.sql").read_text(encoding="utf-8")
    s.migrate(schema)

    a = Article(source="x", url="https://example.com/1", title="t", body="b", published_at=None)
    m = evaluate_article(a, global_keywords=["b"], currency_keywords={"USD": ["x"]})
    s.upsert_article(a, m)
    assert s.seen(a.url)
    s.close()