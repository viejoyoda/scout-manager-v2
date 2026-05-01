"""
Scout Manager — Scraping Engine
Fetches opportunities from all configured sources.
"""
import re
import time
import logging
import requests
import feedparser
from typing import List
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from datetime import datetime

from scraper.sources import (
    RSS_SOURCES, WEB_SOURCES, GOOGLE_SEARCH_QUERIES, REDDIT_SOURCES,
    LATAM_PRODUCERS, INSTITUTIONAL_SOURCES, X_TWITTER_QUERIES,
)

logger = logging.getLogger("scout.scraper")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9,es;q=0.8",
}


def scrape_all() -> List[dict]:
    """Run all scrapers and return a flat list of raw opportunities."""
    results = []

    logger.info("═══ Starting full scrape cycle ═══")

    # 1. INSTITUTIONAL SOURCES (Fondos, CNTV, etc.) — HIGHEST PRIORITY
    for source in INSTITUTIONAL_SOURCES:
        try:
            items = scrape_web_page(source)
            results.extend(items)
            logger.info(f"  ✓ FONDOS [{source['name']}]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ FONDOS [{source['name']}]: {e}")
        time.sleep(2)

    # 2. LATAM PRODUCERS (web scrape + contact info enrichment)
    for source in LATAM_PRODUCERS:
        try:
            items = scrape_web_page(source)
            # Enrich with contact info from source definition
            contact_info = source.get("contact_info", {})
            for item in items:
                item["contact_info"] = contact_info
                item["producer_name"] = source["name"]
            results.extend(items)
            logger.info(f"  ✓ LATAM [{source['name']}]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ LATAM [{source['name']}]: {e}")
        time.sleep(2)

    # 3. RSS Feeds
    for source in RSS_SOURCES:
        try:
            items = scrape_rss(source)
            results.extend(items)
            logger.info(f"  ✓ RSS [{source['name']}]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ RSS [{source['name']}]: {e}")

    # 4. Web Sources (job boards)
    for source in WEB_SOURCES:
        try:
            items = scrape_web_page(source)
            results.extend(items)
            logger.info(f"  ✓ WEB [{source['name']}]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ WEB [{source['name']}]: {e}")
        time.sleep(2)

    # 5. Reddit
    for source in REDDIT_SOURCES:
        try:
            items = scrape_reddit(source)
            results.extend(items)
            logger.info(f"  ✓ Reddit [{source['name']}]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ Reddit [{source['name']}]: {e}")
        time.sleep(2)

    # 6. Google Search (targeted queries)
    for query in GOOGLE_SEARCH_QUERIES:
        try:
            items = scrape_google_search(query)
            results.extend(items)
            logger.info(f"  ✓ Google [{query[:50]}...]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ Google [{query[:50]}...]: {e}")
        time.sleep(3)

    # 7. X/Twitter via Google
    for query in X_TWITTER_QUERIES:
        try:
            items = scrape_google_search(query)
            for item in items:
                item["source"] = "X (Twitter)"
            results.extend(items)
            logger.info(f"  ✓ X/Twitter [{query[12:50]}...]: {len(items)} items")
        except Exception as e:
            logger.error(f"  ✗ X/Twitter: {e}")
        time.sleep(3)

    logger.info(f"═══ Scrape complete: {len(results)} total raw items ═══")
    return results


def scrape_rss(source: dict) -> List[dict]:
    """Parse an RSS feed and extract opportunity-like entries."""
    feed = feedparser.parse(source["url"])
    results = []

    for entry in feed.entries[:20]:  # Limit per source
        title = entry.get("title", "")
        description = entry.get("summary", entry.get("description", ""))
        link = entry.get("link", "")

        # Clean HTML from description
        if description:
            description = BeautifulSoup(description, "html.parser").get_text(
                separator=" ", strip=True
            )[:1000]

        results.append({
            "title": title,
            "description": description,
            "source": source["name"],
            "source_url": link,
            "apply_url": link,
            "category": source.get("category", "compositor"),
            "language": source.get("language", "en"),
            "found_date": datetime.now().isoformat(),
        })

    return results


def scrape_web_page(source: dict) -> List[dict]:
    """Scrape a web page for job/opportunity listings."""
    try:
        resp = requests.get(source["url"], headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.warning(f"Failed to fetch {source['url']}: {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    selectors = source.get("selectors", {})
    results = []

    # Try to find listing containers
    listing_selector = selectors.get("listing", "article, .job-card, .listing")
    listings = soup.select(listing_selector)

    if not listings:
        # Fallback: try to extract any meaningful content
        listings = soup.find_all(["article", "div"], class_=re.compile(
            r"(job|listing|card|post|item|opportunity)", re.I
        ))

    for listing in listings[:15]:
        title_el = listing.select_one(selectors.get("title", "h2, h3, h4"))
        link_el = listing.select_one(selectors.get("link", "a[href]"))

        title = title_el.get_text(strip=True) if title_el else ""
        description = listing.get_text(separator=" ", strip=True)[:500]
        link = ""

        if link_el and link_el.get("href"):
            link = urljoin(source["url"], link_el["href"])

        if title:
            results.append({
                "title": title,
                "description": description,
                "source": source["name"],
                "source_url": link or source["url"],
                "apply_url": link or source["url"],
                "category": source.get("category", "compositor"),
                "language": source.get("language", "en"),
                "found_date": datetime.now().isoformat(),
            })

    return results


def scrape_reddit(source: dict) -> List[dict]:
    """Scrape Reddit JSON API for relevant posts."""
    headers = {**HEADERS, "User-Agent": "ScoutManager/1.0"}
    try:
        resp = requests.get(source["url"], headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except (requests.RequestException, ValueError) as e:
        logger.warning(f"Failed to fetch Reddit {source['name']}: {e}")
        return []

    results = []
    posts = data.get("data", {}).get("children", [])

    for post in posts[:25]:
        post_data = post.get("data", {})
        title = post_data.get("title", "")
        selftext = post_data.get("selftext", "")[:500]
        url = post_data.get("url", "")
        permalink = f"https://www.reddit.com{post_data.get('permalink', '')}"

        # Check if post matches our keywords
        combined_text = f"{title} {selftext}".lower()
        keywords = source.get("keywords", [])

        if any(kw.lower() in combined_text for kw in keywords):
            # Filter out unpaid/free work
            if any(neg in combined_text for neg in
                   ["unpaid", "no budget", "for free", "volunteer", "deferred pay",
                    "no pay", "exposure", "sin pago", "gratis", "sin presupuesto"]):
                continue

            results.append({
                "title": title,
                "description": selftext,
                "source": f"Reddit {source['name']}",
                "source_url": permalink,
                "apply_url": permalink,
                "category": "compositor",
                "language": "en",
                "found_date": datetime.now().isoformat(),
            })

    return results


def scrape_google_search(query: str) -> List[dict]:
    """
    Search Google for opportunities.
    Uses a simple scraping approach with requests.
    """
    search_url = "https://www.google.com/search"
    params = {
        "q": query,
        "num": 10,
        "tbs": "qdr:w",  # Last week results only
    }

    try:
        resp = requests.get(search_url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        logger.warning(f"Google search failed for '{query[:30]}': {e}")
        return []

    soup = BeautifulSoup(resp.text, "html.parser")
    results = []

    # Parse Google search results
    for g in soup.select("div.g, div[data-hveid]"):
        title_el = g.select_one("h3")
        link_el = g.select_one("a[href]")
        snippet_el = g.select_one("div.VwiC3b, span.aCOpRe, div[data-sncf]")

        if not title_el:
            continue

        title = title_el.get_text(strip=True)
        link = link_el.get("href", "") if link_el else ""
        snippet = snippet_el.get_text(strip=True) if snippet_el else ""

        # Skip non-relevant results
        if link.startswith("/search") or not link.startswith("http"):
            continue

        results.append({
            "title": title,
            "description": snippet[:500],
            "source": "Google Search",
            "source_url": link,
            "apply_url": link,
            "category": "compositor" if "pianist" not in query.lower() else "pianista",
            "language": "en",
            "found_date": datetime.now().isoformat(),
        })

    return results
