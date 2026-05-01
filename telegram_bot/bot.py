"""
Scout Manager — Telegram Bot
Delivers strategic alerts and priority signals directly to Jaime.
Now interactive: supports /start and /status commands.
"""
import logging
import asyncio
import threading
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger("scout.telegram")

# Global to store the running app if needed
_app = None

def is_configured() -> bool:
    """Check if Telegram is configured."""
    return bool(TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command."""
    if str(update.effective_chat.id) != str(TELEGRAM_CHAT_ID):
        await update.message.reply_text("⛔ Acceso denegado. Soy un agente de uso privado.")
        return

    await update.message.reply_text(
        "🚀 *¡Scout Manager Activo!*\n\n"
        "Hola Jaime. Estoy patrullando la industria audiovisual por ti.\n"
        "• Te enviaré alertas de productoras LATAM y fondos.\n"
        "• Mi próximo reporte está programado para las **10:00 AM**.\n\n"
        "Comandos:\n"
        "/status - Ver estado actual\n"
        "/ping - Verificar latencia",
        parse_mode="Markdown"
    )

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command."""
    now = datetime.now().strftime("%H:%M:%S")
    await update.message.reply_text(
        f"✅ *Estado:* Operativo 24/7\n"
        f"🕒 *Hora actual:* {now}\n"
        f"📅 *Briefing:* Programado (cada día 10:00 AM)\n"
        f"🏢 *Fuentes:* Fábula, Ibermedia, CinemaChile, etc.",
        parse_mode="Markdown"
    )

async def ping_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /ping command."""
    await update.message.reply_text("🏓 Pong! El agente está despierto.")

def send_telegram_alert(opportunity: dict) -> bool:
    """
    Send a quick alert about a high-match opportunity.
    Uses a standard requests-based approach to avoid async complexity 
    when called from the main scheduler thread.
    """
    import requests
    if not is_configured():
        logger.debug("Telegram not configured yet, skipping alert.")
        return False

    score = opportunity.get("match_score", 0)
    deadline = opportunity.get("deadline", "No especificado")
    urgency = opportunity.get("urgency", "normal")

    emoji = "🚨" if urgency == "high" else "📢" if urgency == "medium" else "📋"
    opp_type = opportunity.get("opportunity_type", "Signal").replace("_", " ").upper()
    action = opportunity.get("action_recommended", "Investigar proactivamente")
    person = opportunity.get("key_person", "")
    role = opportunity.get("key_person_role", "")
    country = f"📍 {opportunity.get('country')}" if opportunity.get("country") else ""

    message = f"""{emoji} *SCOUT: {opp_type}*

🎬 *{opportunity.get('title', 'Sin título')}*
🏢 {opportunity.get('organization', 'N/A')} {country}

💡 *ESTRATEGIA:*
_{action}_

👤 *CONTACTO:*
{person} {f'({role})' if role else '' if person else 'No identificada de momento'}

📊 Match Score: *{score}/100*
⏰ Deadline: *{deadline}*

🔗 [Explorar Oportunidad]({opportunity.get('source_url', '#')})"""

    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True,
    }

    try:
        resp = requests.post(url, json=data, timeout=10)
        resp.raise_for_status()
        return True
    except Exception as e:
        logger.error(f"Telegram send failed: {e}")
        return False

def run_bot_polling():
    """Start the bot in polling mode (blocking)."""
    if not is_configured():
        logger.error("Telegram BOT_TOKEN or CHAT_ID missing.")
        return

    logger.info("🤖 Starting Telegram interaction loop...")
    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("ping", ping_command))
    
    application.run_polling()

def start_bot_thread():
    """Start the bot listening loop in a background thread."""
    bot_thread = threading.Thread(target=run_bot_polling, daemon=True)
    bot_thread.start()
    return bot_thread

def send_test_message() -> bool:
    """Quick test helper."""
    return send_telegram_alert({
        "title": "Test de Sistema Scout",
        "organization": "Replit Engine",
        "match_score": 100,
        "action_recommended": "El bot ahora es interactivo. Prueba escribirle /start"
    })
