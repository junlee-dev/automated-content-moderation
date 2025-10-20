# News Moderation System

AI-powered news monitoring that automatically detects harmful content across multiple sources using BERT.

## What it does
- Scrapes news from Fox News, CNN, BBC, NPR, etc.
- Uses AI to flag toxic/hateful content
- Shows results in a web dashboard with charts

## Quick start
```bash
# Install dependencies
pip install torch transformers flask feedparser requests certifi

# Collect news data
python3 "News Scraper and Moderator.py"

# Start dashboard
python3 dashboard.py

# Open http://localhost:5001
```

## Files
- `News Scraper and Moderator.py` - Main script
- `dashboard.py` - Web server
- `templates/dashboard.html` - Dashboard UI

## Tech stack
Python, BERT AI model, Flask, Chart.js

---
*For educational purposes only*
