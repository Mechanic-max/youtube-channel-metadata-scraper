# YouTube Channel Metadata Scraper

A Selenium and Scrapy Selector scraper that collects video, Shorts, and livestream URLs from a YouTube channel via infinite scrolling, extracts video-level metadata, and exports results to Excel (with optional Google Sheets integration).

> **Archived Project Notice:** This repository is an archived portfolio project. YouTube DOM structures and CSS/XPath selectors change frequently and may require updates before running.

## Features & Workflow

- **Channel Feed Discovery**: Automatically scrolls through a configurable channel's `/videos`, `/shorts`, and `/streams` tabs (`YOUTUBE_CHANNEL_HANDLE`) and logs discovered URLs and content types to `links.csv`.
- **Metadata Extraction**: Opens each URL and extracts `title`, `like`, `views`, `duration`, `published_date`, and `type_of_video`, handling distinct layouts for standard videos/livestreams vs. Shorts.
- **Excel & Google Sheets Export**: Saves records incrementally to `output.xlsx`, with an optional `save_to_google_sheets()` helper authenticated via a Google service account JSON file.

## Project Structure

```text
youtube-channel-metadata-scraper/
├── youtube_scraper.py
├── .env.example
├── requirements.txt
├── .gitignore
└── README.md
```

## Tech Stack

- **Python 3**
- **Selenium** (browser automation & infinite scroll)
- **Scrapy Selector** (XPath parsing)
- **Pandas** & **OpenPyXL** (Excel export)
- **gspread** & **google-auth** (optional Google Sheets sync)
- **python-dotenv** (configuration management)

## Setup & Usage

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

Configure `YOUTUBE_CHANNEL_HANDLE` (and optionally `GOOGLE_CREDENTIALS_FILE` / `GOOGLE_SHEET_NAME`) in `.env`. Uncomment the `target_url` loop in `youtube_scraper.py` on the first run to collect `links.csv`, then run:

```bash
python youtube_scraper.py
```

## Disclaimer

This code is provided for educational and portfolio demonstration purposes only. Always comply with YouTube's Terms of Service and consider using the official YouTube Data API where applicable.
