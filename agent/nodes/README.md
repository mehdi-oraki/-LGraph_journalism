<h1 align="center">Agent Nodes</h1>

# 1. Purpose
Node modules are composable building blocks that share a mutable `state` dictionary. Within the AI-Coffee Ecosystem Core they harvest coffee intelligence (markets, climate, brewing, community) and convert it into colorful digests.

# 2. Files
## 2.1 `news_retrieval.py`
Aggregates trending coffee headlines from Google News (multiple topical queries) plus Reddit community RSS feeds, cleans summaries, tags each item, and enforces at least three price/climate stories before selecting the top 10.
## 2.2 `output_formatting.py`
Builds both Markdown and HTML digests, injecting topic badges, publication timestamps, summaries, trend indicators, and the list of RSS/strategic references for traceability.

