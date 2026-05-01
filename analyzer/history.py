"""
Scout Manager — Competition History Tracker
Tracks recurring competitions and their past winners.
"""
import logging
import requests
from typing import List, Optional
from bs4 import BeautifulSoup

from database.models import save_competition, save_past_winner, get_competition_winners
from scraper.sources import RECURRING_COMPETITIONS

logger = logging.getLogger("scout.history")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    ),
}


def update_competition_history():
    """Update the database with recurring competition info and past winners."""
    logger.info("Updating competition history database...")

    for comp in RECURRING_COMPETITIONS:
        comp_id = save_competition(comp)
        logger.info(f"  Registered competition: {comp['name']}")

        # Try to find past winners
        try:
            winners = search_past_winners(comp["name"])
            for winner in winners:
                save_past_winner(comp_id, winner)
            if winners:
                logger.info(f"    Found {len(winners)} past winners")
        except Exception as e:
            logger.warning(f"    Could not fetch winners for {comp['name']}: {e}")


def search_past_winners(competition_name: str) -> List[dict]:
    """Search for past winners of a competition via Google."""
    query = f'"{competition_name}" winner OR ganador OR results'
    search_url = "https://www.google.com/search"
    params = {"q": query, "num": 5}

    try:
        resp = requests.get(search_url, params=params, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
    except requests.RequestException:
        return []

    winners = []
    for result in soup.select("div.g")[:5]:
        snippet_el = result.select_one("div.VwiC3b, span.aCOpRe")
        link_el = result.select_one("a[href]")

        if snippet_el:
            text = snippet_el.get_text(strip=True)
            link = link_el.get("href", "") if link_el else ""

            # Try to extract year and winner name (basic heuristic)
            import re
            year_match = re.search(r"20\d{2}", text)
            year = int(year_match.group()) if year_match else None

            if year:
                winners.append({
                    "year": year,
                    "name": text[:100],
                    "info": text[:200],
                    "project": "",
                    "url": link,
                })

    return winners


def get_competition_intelligence(competition_name: str) -> Optional[dict]:
    """Get formatted intelligence about a competition for the newsletter."""
    winners = get_competition_winners(competition_name)
    if not winners:
        return None

    return {
        "competition": competition_name,
        "winners": winners[:5],
        "total_tracked": len(winners),
    }
