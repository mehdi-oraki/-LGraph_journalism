<h1 align="center">AI-Coffee Ecosystem Core</h1>

A strategic Asynchronous Programming in LangGraph agentic workflow that fuses commodity intelligence, climate risk signals, brewing innovations, and social sentiment into one vibrant HTML/Markdown briefing. All signals are sourced from completely free, publicly available RSS feeds—no API keys, subscriptions, or paywalls.

## Table of Contents

- [Overview](#1-overview)
- [Features](#2-features)
- [Project Structure](#3-project-structure)
- [Installation](#4-installation)
  - [4.1. Prerequisites](#41-prerequisites)
  - [4.2. Local Installation](#42-local-installation)
  - [4.3. Docker Installation](#43-docker-installation)
- [Usage](#5-usage)
  - [5.1. Running Locally](#51-running-locally)
  - [5.2. Running with Docker](#52-running-with-docker)
- [Workflow](#6-workflow)
- [Output](#7-output)
- [Data Sources](#8-data-sources)
- [Technical Details](#9-technical-details)
- [Development](#10-development)
- [Contributing](#11-contributing)
- [License](#12-license)

## 1. Overview

AI-Coffee Ecosystem Core is an intelligent news aggregation system that continuously:

- Gathers the top 10 fresh coffee headlines across markets, climate science, brewing R&D, and community chatter
- Guarantees at least three entries focused on price dynamics or climate influence
- Surfaces social opinions via Reddit coffee communities alongside mainstream media
- Produces both a polished HTML experience (with imagery, badges, and color coding) and a Markdown brief for quick sharing

The system operates entirely on free, publicly available RSS feeds—no API keys, subscriptions, or paywalls required.

## 2. Features

- **Price & Climate Assurance** – At least three items every run explicitly cover pricing moves or climate stressors impacting coffee supply
- **Brewing & Community Pulse** – Dedicated feeds track new brewing techniques, gear launches, and opinions from r/Coffee and r/espresso
- **Colorful HTML Intelligence Board** – Responsive layout, topic badges, and curated imagery present insights visually
- **Traceable Sources** – Every feed URL is listed so analysts can validate or dive deeper
- **Trend Scoring** – Each article receives a trend score based on recency, topic relevance, and keyword matching
- **Docker Support** – Fully containerized for easy deployment and consistent environments

## 3. Project Structure

```
LGraphjournalism/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── main.py                  # Application entry point
├── Dockerfile               # Docker container definition
├── docker-compose.yml       # Docker Compose configuration
├── .gitignore              # Git ignore rules
├── .dockerignore           # Docker ignore rules
├── agent/
│   ├── __init__.py
│   ├── graph.py            # LangGraph workflow wiring
│   ├── nodes/
│   │   ├── __init__.py
│   │   ├── news_retrieval.py     # Multi-source intelligence collector
│   │   └── output_formatting.py  # Markdown + HTML digest builder
│   └── utils/
│       ├── __init__.py
│       └── web_scraper.py        # RSS helpers and HTTP utilities
└── output/                  # Generated reports (created at runtime)
    ├── coffee_industry_report.md
    └── coffee_industry_report.html
```

## 4. Installation

### 4.1. Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Docker and Docker Compose (optional, for containerized deployment)

### 4.2. Local Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/LGraphjournalism.git
cd LGraphjournalism
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### 4.3. Docker Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/LGraphjournalism.git
cd LGraphjournalism
```

2. Build and run with Docker Compose:
```bash
docker-compose up --build
```

Or build and run manually:
```bash
docker build -t coffee-agent .
docker run -v $(pwd)/output:/app/output coffee-agent
```

## 5. Usage

### 5.1. Running Locally

Simply execute the main script:

```bash
python main.py
```

The application will:
1. Fetch news from multiple RSS sources
2. Process and rank articles
3. Generate both Markdown and HTML reports
4. Save outputs to the `output/` directory
5. Print the total elapsed runtime once execution finishes (helpful for monitoring performance improvements)

### 5.2. Running with Docker

Using Docker Compose (recommended):
```bash
docker-compose up
```

Using Docker directly:
```bash
docker run -v $(pwd)/output:/app/output coffee-agent
```

The `output/` directory will be mounted as a volume, so generated reports will be available on your host machine.

## 6. Workflow

The system follows a two-stage LangGraph workflow:

1. **News Retrieval Node** (`agent/nodes/news_retrieval.py`)
   - Queries Google News RSS (market, climate, brewing, supply chain) and Reddit RSS
   - Deduplicates links based on URL and title
   - Tags each item with topic categories (price, climate, brewing, community, innovation, general)
   - Enforces the price/climate quota (minimum 3 items)
   - Calculates trend scores and interest scores
   - Selects top 10 articles

2. **Output Formatting Node** (`agent/nodes/output_formatting.py`)
   - Writes Markdown digest with structured article cards
   - Generates HTML dashboard with:
     - Topic badges with color coding
     - Trend indicators with visual graphs
     - Publication timestamps
     - Source attribution
     - "Suggestion of the Day" feature
   - Saves both formats to `output/` directory

## 7. Output

Located in `output/` after each run:

- **`coffee_industry_report.md`** – Text brief for quick sharing or archival
  - Structured article cards with metadata
  - Source URLs
  - Extended intelligence references
  - Suggestion of the day (if available)

- **`coffee_industry_report.html`** – Rich, colorful dashboard ready for browsers or internal portals
  - Responsive design with dark theme
  - Visual trend indicators
  - Topic color coding
  - Mobile-friendly layout

## 8. Data Sources

### Primary RSS Feeds

- Google News RSS queries:
  - Coffee price & market trends
  - Climate impact on coffee production
  - Brewing innovations
  - Specialty coffee trends
  - Supply chain news
- Reddit RSS feeds:
  - r/Coffee community discussions
  - r/espresso brewing techniques

### Extended Intelligence Stack

The system references these sources for deeper research:

1. **International Coffee Organization (ICO)** – Global prices, production stats, trade data
2. **World Bank Commodity Prices** – Historical coffee price data
3. **USDA Coffee: World Markets and Trade** – Production, consumption, trade forecasts
4. **Investing.com Commodities** – Real-time & historical price data
5. **UN Comtrade Database** – Global trade statistics
6. **Reddit Coffee Community** – Consumer sentiment, brewing trends
7. **Twitter/X Coffee Hashtags** – Social sentiment, brewing innovations
8. **Specialty Coffee Association (SCA)** – Research, standards, brewing methods
9. **Google Trends – Coffee** – Search volume trends
10. **NOAA Climate Data Online** – Weather and climate data

## 9. Technical Details

### Technology Stack

- **Orchestration**: LangGraph for workflow management
- **RSS Parsing**: Feedparser for RSS feed processing
- **HTML Parsing**: BeautifulSoup4 for content extraction and cleaning
- **HTTP Requests**: Requests library for web scraping
- **Containerization**: Docker for consistent deployment

### Key Components

- **State Management**: TypedDict-based state passing between nodes
- **Scoring Algorithm**: Multi-factor scoring based on recency, topic relevance, and keyword matching
- **Deduplication**: URL + title signature matching to prevent duplicates
- **Error Handling**: Graceful degradation when feeds are unavailable

### Performance Considerations

- RSS feeds are fetched with timeout protection
- User-agent rotation to avoid blocking
- Efficient deduplication using set-based signatures
- Minimal dependencies for fast startup

## 10. Development

### Project Structure Guidelines

- Each module has a clear, single responsibility
- Node functions receive and return state dictionaries
- Utility functions are kept in `agent/utils/`
- Configuration constants are defined at module level

### Adding New Data Sources

To add new RSS feeds, edit `agent/nodes/news_retrieval.py`:

1. Add a new entry to `SOURCE_CONFIGS` with:
   - `name`: Display name for the source
   - `url`: RSS feed URL
   - `topic`: One of: price, climate, brewing, innovation, community, general

2. Adjust `TOPIC_WEIGHTS` if needed to prioritize new topics

### Extending Output Format

To modify report formatting, edit `agent/nodes/output_formatting.py`:

- `_build_markdown()`: Markdown report structure
- `_build_html()`: HTML report structure and styling
- `_html_card()`: Individual article card HTML
- `_markdown_card()`: Individual article card Markdown

## 11. Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

- Follow PEP 8 Python style guide
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and modular

## 12. License

This project is open source and available under the MIT License.

---

**Note**: All components run on free, anonymous HTTP endpoints. The system can be extended with additional RSS/social sources by editing the configuration in `agent/nodes/news_retrieval.py`.
