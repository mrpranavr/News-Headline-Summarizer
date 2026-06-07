# News Headline Summarizer

Fetch tech headlines from multiple RSS feeds **in parallel**, then use [Claude](https://www.anthropic.com/) to summarize each source and spot themes across the stories.

Built as a small Python async demo: concurrent HTTP with `aiohttp` and `asyncio.TaskGroup`, plus streaming LLM responses via the Anthropic SDK.

---

## What it does

1. **Fetches** RSS feeds from Hacker News, BBC Tech, Ars Technica, and The Verge at the same time.
2. **Parses** the top headlines from each feed (RSS 2.0 and Atom).
3. **Summarizes** each source with Claude Sonnet, streaming the response to your terminal.
4. **Reports** how long the fetch phase took and how many feeds succeeded.

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│ Hacker News │     │  BBC Tech   │     │ Ars Technica│     │  The Verge  │
└──────┬──────┘     └──────┬──────┘     └──────┬──────┘     └──────┬──────┘
       │                   │                   │                   │
       └───────────────────┴───────────────────┴───────────────────┘
                                    │
                          asyncio.TaskGroup (parallel fetch)
                                    │
                                    ▼
                          Parse XML → top 3 headlines per feed
                                    │
                                    ▼
                    Claude API (streaming summary per source)
                                    │
                                    ▼
                          Printed to terminal
```

---

## Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.12+ |
| [uv](https://docs.astral.sh/uv/) (recommended) | latest |
| Anthropic API key | [console.anthropic.com](https://console.anthropic.com/) |

You also need network access to reach the RSS feeds and the Anthropic API.

---

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/mrpranavr/News-Headline-Summarizer.git
cd News-Headline-Summarizer
```

### 2. Install dependencies

**With uv (recommended)** — uses the lockfile for reproducible installs:

```bash
uv sync
```

**With pip** — if you prefer a standard virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install "aiohttp>=3.14.0" "anthropic>=0.107.0" "dotenv>=0.9.9"
```

### 3. Configure your API key

Create a `.env` file in the project root (this file is gitignored):

```bash
ANTHROPIC_API_KEY=your_api_key_here
```

The app loads this automatically via `python-dotenv` when `main.py` starts. You can also export the variable in your shell:

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

### 4. Run the app

**With uv:**

```bash
uv run python main.py
```

**With an activated virtual environment:**

```bash
python main.py
```

---

## Example output

```
✅ Done in 1.2s  (4/4 feeds OK)

──────────────────────────────────────────────────
📰 Hacker News
──────────────────────────────────────────────────
  • Headline one
  • Headline two
  • Headline three

✦ Claude's take: A short summary of the headlines and any connections between them...

──────────────────────────────────────────────────
📰 BBC Tech
...

══════════════════════════════════════════════════
All feeds summarised. Happy reading!
```

---

## Project structure

```
.
├── main.py           # Entry point: fetch, parse, summarize
├── pyproject.toml    # Project metadata and dependencies
├── uv.lock           # Locked dependency versions (uv)
├── .python-version   # Python 3.12
└── .env              # Your API key (create locally, not committed)
```

---

## Configuration

You can tweak behavior in `main.py`:

| Setting | Default | Description |
|---------|---------|-------------|
| `RSS_FEEDS` | 4 tech sources | Map of display name → feed URL |
| `MAX_NUMBER_OF_FEEDS` | `3` | Headlines pulled per source |
| `MODEL` | `claude-sonnet-4-5` | Anthropic model used for summaries |

To add or remove a feed, edit the `RSS_FEEDS` dictionary. Commented entries (e.g. Reuters) can be re-enabled by uncommenting the line.

---

## How it works (technical overview)

- **`fetch_feed`** — Async HTTP GET with `aiohttp`, then XML parsing with `xml.etree.ElementTree`. Supports both `<item>` (RSS) and `<atom:entry>` (Atom) elements.
- **`main`** — Opens a single `ClientSession` and launches all fetches inside `asyncio.TaskGroup` so they run concurrently.
- **`summarize_feeds` / `summarize_feed`** — Sends each feed’s headlines to Claude with a short prompt, streaming tokens to stdout as they arrive.

Dependencies (from `pyproject.toml`):

- **aiohttp** — async HTTP client
- **anthropic** — Claude API SDK
- **dotenv** — load environment variables from `.env`

---

## Troubleshooting

| Issue | What to try |
|-------|-------------|
| `AuthenticationError` or missing API key | Ensure `ANTHROPIC_API_KEY` is set in `.env` or your environment |
| Feed count shows `0/4 feeds OK` | Check your network; some feeds block certain regions or require HTTPS |
| `ModuleNotFoundError` | Run `uv sync` or activate your venv and reinstall dependencies |
| Wrong Python version | Use Python 3.12+ (`pyenv install 3.12` or install from [python.org](https://www.python.org/downloads/)) |

---

## License

This project is provided as-is for learning and experimentation. Check individual feed terms of use if you extend or redistribute summaries.
