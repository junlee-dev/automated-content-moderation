import feedparser
import torch
from transformers import pipeline
import os
import ssl
import certifi

ssl_context = ssl.create_default_context(cafile=certifi.where())

feedparser.PREFERRED_XML_PARSERS = ["html.parser"]

# Multiple news sources referenced
NEWS_SOURCES = {
    "Fox News": "https://moxie.foxnews.com/google-publisher/politics.xml",
    "CNN": "http://rss.cnn.com/rss/edition.rss",
    "BBC": "http://feeds.bbci.co.uk/news/rss.xml",
    "Reuters": "https://feeds.reuters.com/reuters/topNews",
    "AP News": "https://feeds.apnews.com/rss/ap/topnews",
    "NPR": "https://feeds.npr.org/1001/rss.xml"
}

def fetch_feed(url):
    try:
        return feedparser.parse(url)
    except:
        try:
            return feedparser.parse(url, ssl_context=ssl_context)
        except Exception as e:
            print(f"Error fetching feed with SSL context: {str(e)}")
            return None

def setup_moderation():
    try:
        device = 0 if torch.cuda.is_available() else -1
        return pipeline(
            "text-classification",
            model="unitary/toxic-bert",
            tokenizer="unitary/toxic-bert",
            device=device
        )
    except Exception as e:
        print(f"Error setting up moderation pipeline: {str(e)}")
        return None

moderation_model = setup_moderation()

def moderate_content(text):
    if moderation_model is None:
        return {"error": "Moderation model not initialized"}
        
    try:
        result = moderation_model(text)
        label = result[0]['label'].lower()
        score = result[0]['score']

        harmful_labels = ["toxic", "hate", "insult", "sexual"]
        if any(harmful_label in label for harmful_label in harmful_labels):
            if score >= 0.9:
                severity = "risk: high"
            elif score >= 0.7:
                severity = "risk: medium"
            elif score >= 0.5:
                severity = "risk: low"
            else:
                severity = "risk: none"
            flagged = severity != "risk: none"
        else:
            severity = "risk: none"
            flagged = False

        return {
            "content": text[:500],
            "flagged": flagged,
            "severity": severity,
            "reason": label if flagged else "Safe",
            "confidence": score
        }
    except Exception as e:
        return {"error": str(e)}

def log_results(results):
    try:
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
            
        log_path = os.path.join(log_dir, "moderation_log.txt")
        with open(log_path, "a", encoding='utf-8') as log_file:
            for result in results:
                log_file.write(str(result) + "\n")
    except Exception as e:
        print(f"Error logging results: {str(e)}")

def fetch_and_moderate_rss(feed_url, source_name, limit=5):
    try:
        print(f"Attempting to fetch RSS feed from: {source_name} - {feed_url}")
        feed = fetch_feed(feed_url)
        
        if feed is None:
            print(f"Failed to fetch feed from {source_name}")
            return []
            
        if not feed.entries:
            print(f"No entries found in the RSS feed from {source_name}")
            return []
            
        entries = feed.entries[:limit]
        moderation_results = []

        for entry in entries:
            headline = entry.get("title", "")
            summary = entry.get("summary", "")
            content_to_moderate = f"{headline}\n{summary}"

            mod_result = moderate_content(content_to_moderate)
            print(f"[{source_name}] Headline: {headline}")
            print(f"[{source_name}] Moderation: {mod_result}")
            print("-" * 60)

            moderation_results.append({
                "source": source_name,
                "headline": headline,
                "summary": summary,
                "moderation": mod_result,
                "timestamp": entry.get("published", "")
            })

        return moderation_results
        
    except Exception as e:
        print(f"Error processing RSS feed from {source_name}: {str(e)}")
        return []

def moderate_all_sources(limit_per_source=3):
    """Moderate content from all news sources"""
    all_results = []
    
    for source_name, feed_url in NEWS_SOURCES.items():
        print(f"\n=== Processing {source_name} ===")
        results = fetch_and_moderate_rss(feed_url, source_name, limit_per_source)
        all_results.extend(results)
    
    # Log all results
    if all_results:
        log_results(all_results)
        
    return all_results

if __name__ == "__main__":
    moderate_all_sources()