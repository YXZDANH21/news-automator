CREATE TABLE IF NOT EXISTS articles (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  url TEXT NOT NULL UNIQUE,
  url_hash TEXT NOT NULL,
  source TEXT NOT NULL,
  title TEXT,
  published_at TEXT,
  matched_currencies TEXT,
  matched_keywords TEXT,
  news_type TEXT,
  posted_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_articles_url_hash ON articles(url_hash);
CREATE INDEX IF NOT EXISTS idx_articles_published_at ON articles(published_at);
