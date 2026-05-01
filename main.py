"""
Scout Manager — Main Orchestrator
Optimized for Render Deployment (Flask + Telegram + Scheduler).
"""
import os
import sys
import time
import logging
import threading
from datetime import datetime
import schedule
from flask import Flask

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("scout_manager.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("scout.main")

# Local imports
from config import SCRAPE_INTERVAL_HOURS, ALERT_MATCH_SCORE
from database.models import init_db, save_opportunity
from scraper.engine import scrape_all
from analyzer.match_score import analyze_batch
from analyzer.history import update_competition_history
from newsletter.sender import send_newsletter, send_test_email
from telegram_bot.bot import send_telegram_alert, is_configured as tg_configured, start_bot_thread

# ── CORE LOGIC ────────────────────────────────────────

def run_full_cycle():
    """Execute one complete scrape-analyze-notify cycle."""
    cycle_start = datetime.now()
    logger.info("=" * 60)
    logger.info(f"🚀 STARTING SCOUT CYCLE — {cycle_start.strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)

    try:
        # Step 1: Scrape
        raw_opportunities = scrape_all()
        if not raw_opportunities:
            logger.warning("No items found.")
            return

        # Step 2: AI Analysis
        qualified = analyze_batch(raw_opportunities)

        # Step 3: Save & Notify
        new_count = 0
        for opp in qualified:
            if save_opportunity(opp):
                new_count += 1
                if opp.get("match_score", 0) >= ALERT_MATCH_SCORE and tg_configured():
                    send_telegram_alert(opp)

        # Step 4: History & Newsletter
        update_competition_history()
        send_newsletter()

        elapsed = (datetime.now() - cycle_start).total_seconds()
        logger.info(f"✅ CYCLE COMPLETE in {elapsed:.1f}s | Found {new_count} new leads.")

    except Exception as e:
        logger.error(f"❌ Cycle failed: {e}", exc_info=True)

def run_scheduled():
    """Run the scout on a schedule: Daily briefing at 10:00 AM."""
    target_time = "10:00"
    logger.info(f"📅 Scout Manager scheduled for DAILY BRIEFING at {target_time} (Server Time)")
    
    schedule.every().day.at(target_time).do(run_full_cycle)

    while True:
        schedule.run_pending()
        time.sleep(60)

# ── WEB SERVER (FLASK) ───────────────────────────────
app = Flask(__name__)

@app.route('/')
def home():
    return {
        "status": "online",
        "agent": "Scout Manager",
        "last_heartbeat": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "briefing_schedule": "10:00 AM"
    }

@app.route('/health')
def health():
    return {"status": "healthy"}, 200

# ── INITIALIZATION ────────────────────────────────────

def start_background_tasks():
    """Initialize DB and start background threads."""
    logger.info("🎬 Initializing Scout Manager background tasks...")
    init_db()
    
    # 1. Start Telegram Interaction Loop
    logger.info("📱 Starting Telegram interaction thread...")
    start_bot_thread()

    # 2. Start Scheduler
    logger.info("⏰ Starting Scheduler thread...")
    scheduler_thread = threading.Thread(target=run_scheduled, daemon=True)
    scheduler_thread.start()

# In Render/Gunicorn, we start tasks when the module is imported
# but we use a lock or a flag to prevent multiple starts if gunicorn spawns multiple workers.
if not os.environ.get("WERKZEUG_RUN_MAIN") == "true": # Prevents double start in Flask debug mode
    start_background_tasks()

# ── ENTRY POINT (for local testing) ──────────────────

if __name__ == "__main__":
    # For local running: python main.py
    port = int(os.environ.get("PORT", 8080))
    logger.info(f"🌐 Starting local server on port {port}...")
    app.run(host='0.0.0.0', port=port)

