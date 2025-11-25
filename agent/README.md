<h1 align="center">Agent Package</h1>

# 1. Overview
The `agent` package hosts the “AI-Coffee Ecosystem Core” workflow. Its modules gather coffee intelligence from free online sources (markets, climate science, brewing innovation, and social sentiment) and render the findings into colorful digests.

# 2. Structure
## 2.1 `nodes/`
Execution units that harvest multi-topic coffee news and format the final Markdown/HTML briefings.
## 2.2 `utils/`
Common helpers (RSS parsing, HTTP fetching, HTML sanitation) that keep node logic concise.
## 2.3 `graph.py`
Defines the LangGraph state machine (news retrieval → formatting) and surfaces a compiled agent for `main.py`.

# 3. Key Files
## 3.1 `graph.py`
Central orchestration that wires nodes, controls run order, and defines the state schema including HTML report paths.
## 3.2 `nodes/news_retrieval.py`
Scans curated Google News and Reddit RSS feeds, tags each result (price, climate, brewing, community, etc.), enforces at least three price/climate stories, and deduplicates URLs.
## 3.3 `nodes/output_formatting.py`
Builds the dual-output digest: a concise Markdown brief and a full-color HTML page with topic badges, trend indicators, and source listings.

