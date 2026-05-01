"""
Scout Manager — Database Models
SQLite database for tracking opportunities, competitions, and sent alerts.
"""
import sqlite3
import os
from datetime import datetime
from typing import Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "scout_manager.db")


def get_connection():
    """Get a database connection with row factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    """Initialize database tables."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            source TEXT NOT NULL,
            source_url TEXT,
            apply_url TEXT,
            organization TEXT,
            organization_website TEXT,
            project_type TEXT,
            opportunity_type TEXT,
            match_score INTEGER DEFAULT 0,
            match_reason TEXT,
            action_recommended TEXT,
            key_person TEXT,
            key_person_role TEXT,
            country TEXT,
            deadline TEXT,
            deadline_date TEXT,
            is_paid INTEGER DEFAULT 1,
            urgency TEXT DEFAULT 'normal',
            category TEXT DEFAULT 'compositor',
            language TEXT DEFAULT 'en',
            found_date TEXT NOT NULL,
            status TEXT DEFAULT 'new',
            UNIQUE(title, source_url)
        );

        CREATE TABLE IF NOT EXISTS competitions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            website TEXT,
            frequency TEXT,
            typical_deadline TEXT,
            last_checked TEXT,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS past_winners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            competition_id INTEGER NOT NULL,
            year INTEGER,
            winner_name TEXT,
            winner_info TEXT,
            project_title TEXT,
            source_url TEXT,
            FOREIGN KEY (competition_id) REFERENCES competitions(id)
        );

        CREATE TABLE IF NOT EXISTS sent_alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            opportunity_id INTEGER NOT NULL,
            channel TEXT NOT NULL,
            sent_at TEXT NOT NULL,
            FOREIGN KEY (opportunity_id) REFERENCES opportunities(id)
        );

        CREATE TABLE IF NOT EXISTS scrape_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source TEXT NOT NULL,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            items_found INTEGER DEFAULT 0,
            items_matched INTEGER DEFAULT 0,
            status TEXT DEFAULT 'running',
            error TEXT
        );
    """)

    conn.commit()
    conn.close()


def save_opportunity(opp: dict) -> Optional[int]:
    """Save an opportunity to the database. Returns ID or None if duplicate."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO opportunities
            (title, description, source, source_url, apply_url, organization,
             organization_website, project_type, opportunity_type, match_score,
             match_reason, action_recommended, key_person, key_person_role,
             country, deadline, deadline_date, is_paid, urgency, category,
             language, found_date, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            opp.get("title", ""),
            opp.get("description", ""),
            opp.get("source", ""),
            opp.get("source_url", ""),
            opp.get("apply_url", ""),
            opp.get("organization", ""),
            opp.get("organization_website", ""),
            opp.get("project_type", ""),
            opp.get("opportunity_type", ""),
            opp.get("match_score", 0),
            opp.get("match_reason", ""),
            opp.get("action_recommended", ""),
            opp.get("key_person", ""),
            opp.get("key_person_role", ""),
            opp.get("country", ""),
            opp.get("deadline", ""),
            opp.get("deadline_date", ""),
            opp.get("is_paid", 1),
            opp.get("urgency", "normal"),
            opp.get("category", "compositor"),
            opp.get("language", "en"),
            datetime.now().isoformat(),
            "new",
        ))
        conn.commit()
        return cursor.lastrowid if cursor.rowcount > 0 else None
    finally:
        conn.close()


def get_unsent_opportunities(channel: str = "email"):
    """Get opportunities that haven't been sent via a specific channel."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT o.* FROM opportunities o
            WHERE o.status = 'new'
            AND o.match_score >= 70
            AND o.id NOT IN (
                SELECT opportunity_id FROM sent_alerts WHERE channel = ?
            )
            ORDER BY o.match_score DESC
        """, (channel,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def mark_as_sent(opportunity_id: int, channel: str):
    """Mark an opportunity as sent via a channel."""
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO sent_alerts (opportunity_id, channel, sent_at) VALUES (?, ?, ?)",
            (opportunity_id, channel, datetime.now().isoformat()),
        )
        conn.commit()
    finally:
        conn.close()


def save_competition(comp: dict) -> int:
    """Save or update a competition."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO competitions
            (name, website, frequency, typical_deadline, last_checked, notes)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            comp["name"], comp.get("website", ""),
            comp.get("frequency", "annual"),
            comp.get("typical_deadline", ""),
            datetime.now().isoformat(),
            comp.get("notes", ""),
        ))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def save_past_winner(competition_id: int, winner: dict):
    """Save a past winner for a competition."""
    conn = get_connection()
    try:
        conn.execute("""
            INSERT OR IGNORE INTO past_winners
            (competition_id, year, winner_name, winner_info, project_title, source_url)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            competition_id,
            winner.get("year"),
            winner.get("name", ""),
            winner.get("info", ""),
            winner.get("project", ""),
            winner.get("url", ""),
        ))
        conn.commit()
    finally:
        conn.close()


def get_competition_winners(competition_name: str):
    """Get past winners for a competition."""
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT pw.* FROM past_winners pw
            JOIN competitions c ON pw.competition_id = c.id
            WHERE c.name = ?
            ORDER BY pw.year DESC
        """, (competition_name,))
        return [dict(row) for row in cursor.fetchall()]
    finally:
        conn.close()


def log_scrape(source: str, items_found: int = 0, items_matched: int = 0,
               status: str = "done", error: str = None):
    """Log a scraping run."""
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO scrape_log (source, started_at, finished_at, items_found,
                                     items_matched, status, error)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            source, datetime.now().isoformat(), datetime.now().isoformat(),
            items_found, items_matched, status, error,
        ))
        conn.commit()
    finally:
        conn.close()


# Initialize on import
init_db()
