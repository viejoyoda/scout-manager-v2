"""
Scout Manager — Email Newsletter Sender
Sends HTML newsletters via Gmail SMTP.
"""
import smtplib
import logging
from typing import List
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

from config import GMAIL_USER, GMAIL_APP_PASSWORD, EMAIL_RECIPIENTS
from database.models import get_unsent_opportunities, mark_as_sent
from analyzer.history import get_competition_intelligence
from scraper.sources import RECURRING_COMPETITIONS

logger = logging.getLogger("scout.newsletter")


def build_newsletter_html(opportunities: List[dict]) -> str:
    """Build a beautiful HTML newsletter from opportunities."""
    now = datetime.now()
    date_str = now.strftime("%d de %B, %Y")

    # Separate by category
    compositor_opps = [o for o in opportunities if o.get("category") != "pianista"]
    pianist_opps = [o for o in opportunities if o.get("category") == "pianista"]
    high_match = [o for o in opportunities if o.get("match_score", 0) >= 85]

    # Build competition intelligence section
    comp_intel_html = ""
    for comp in RECURRING_COMPETITIONS[:3]:
        intel = get_competition_intelligence(comp["name"])
        if intel and intel["winners"]:
            winners_html = ""
            for w in intel["winners"][:3]:
                winners_html += f"""
                <tr>
                    <td style="padding:6px 12px;border-bottom:1px solid #333;">{w.get('year', '?')}</td>
                    <td style="padding:6px 12px;border-bottom:1px solid #333;">{w.get('name', 'N/A')[:80]}</td>
                </tr>"""
            comp_intel_html += f"""
            <div style="margin-bottom:20px;padding:16px;background:#1a1a2e;border-radius:8px;">
                <h4 style="color:#e94560;margin:0 0 10px;">🏆 {comp['name']}</h4>
                <p style="color:#888;font-size:13px;margin:0 0 8px;">Frecuencia: {comp.get('frequency', 'Anual')} | Deadline típico: {comp.get('typical_deadline', 'Varía')}</p>
                <table style="width:100%;color:#ccc;font-size:13px;">
                    <tr style="color:#e94560;"><th style="text-align:left;padding:6px 12px;">Año</th><th style="text-align:left;padding:6px 12px;">Ganador/Info</th></tr>
                    {winners_html}
                </table>
            </div>"""

    # Build opportunity cards
    def opp_card(opp, emoji="🎬"):
        score = opp.get("match_score", 0)
        bar_width = score
        urgency_color = "#e94560" if opp.get("urgency") == "high" else "#ffc107" if opp.get("urgency") == "medium" else "#4ecca3"
        deadline = opp.get("deadline", "No especificado")
        
        # Intelligence details
        opp_type = opp.get("opportunity_type", "Signal").replace("_", " ").title()
        action = opp.get("action_recommended", "Investigar proyecto")
        person = opp.get("key_person", "No identificada")
        role = opp.get("key_person_role", "")
        country = opp.get("country", "")
        
        person_html = f"<br>👤 <strong>Contacto:</strong> {person} {f'({role})' if role else ''}" if person != "No identificada" else ""
        country_html = f" &nbsp;|&nbsp; 📍 {country}" if country else ""
        
        return f"""
        <div style="margin-bottom:20px;padding:20px;background:#16213e;border-left:5px solid {urgency_color};border-radius:0 8px 8px 0;box-shadow:0 4px 6px rgba(0,0,0,0.1);">
            <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
                <span style="background:{urgency_color}22;color:{urgency_color};padding:2px 8px;border-radius:4px;font-size:11px;font-weight:bold;text-transform:uppercase;">
                    {opp_type}
                </span>
                <span style="color:#888;font-size:11px;">{opp.get('source', 'Web')}</span>
            </div>
            
            <h3 style="color:#e8e8e8;margin:4px 0 8px;font-size:17px;line-height:1.3;">{emoji} {opp.get('title', 'Sin título')}</h3>
            
            <p style="color:#4ecca3;font-size:13px;margin:0 0 10px;font-weight:bold;background:#4ecca311;padding:8px;border-radius:4px;border-left:3px solid #4ecca3;">
                💡 RECOMENDACIÓN: {action}
            </p>
            
            <p style="color:#aaa;font-size:13px;margin:8px 0;line-height:1.4;">
                {opp.get('match_reason', '')}
            </p>
            
            <div style="margin:12px 0 8px;font-size:12px;color:#888;border-top:1px solid #ffffff11;padding-top:10px;">
                🏢 <strong>Organismo:</strong> {opp.get('organization', 'N/A')}{country_html}
                {person_html}
            </div>
            
            <div style="margin:12px 0;">
                <div style="display:flex;justify-content:space-between;font-size:12px;margin-bottom:4px;">
                    <span style="color:#4ecca3;font-weight:bold;">Match Score: {score}/100</span>
                    <span style="color:{urgency_color};">⏰ {deadline}</span>
                </div>
                <div style="background:#0d1b2a;border-radius:4px;height:10px;">
                    <div style="background:linear-gradient(90deg,#4ecca3,#e94560);width:{bar_width}%;height:10px;border-radius:4px;"></div>
                </div>
            </div>
            
            <div style="margin-top:15px;text-align:right;">
                <a href="{opp.get('apply_url', '#')}" style="display:inline-block;padding:10px 25px;background:#e94560;color:#fff;text-decoration:none;border-radius:6px;font-size:13px;font-weight:bold;transition:background 0.2s;">
                    Explorar Señal →
                </a>
            </div>
        </div>"""

    high_match_html = "\n".join(opp_card(o, "🔥") for o in high_match) if high_match else '<p style="color:#888;">No hay oportunidades destacadas hoy.</p>'
    compositor_html = "\n".join(opp_card(o, "🎬") for o in compositor_opps if o not in high_match) if compositor_opps else ""
    pianist_html = "\n".join(opp_card(o, "🎹") for o in pianist_opps) if pianist_opps else ""

    html = f"""
    <!DOCTYPE html>
    <html>
    <head><meta charset="utf-8"></head>
    <body style="margin:0;padding:0;background:#0a0a1a;font-family:'Segoe UI',Arial,sans-serif;">
        <div style="max-width:640px;margin:0 auto;background:#0d1117;color:#e8e8e8;">
            <!-- Header -->
            <div style="background:linear-gradient(135deg,#0d1b2a,#1b2838);padding:30px;text-align:center;border-bottom:3px solid #e94560;">
                <h1 style="margin:0;font-size:24px;color:#fff;">🎯 SCOUT MANAGER</h1>
                <p style="margin:8px 0 0;color:#4ecca3;font-size:14px;">Reporte para Jaime Ramos · {date_str}</p>
                <p style="margin:4px 0 0;color:#888;font-size:12px;">
                    {len(opportunities)} oportunidades encontradas · {len(high_match)} destacadas
                </p>
            </div>

            <div style="padding:24px;">
                <!-- Destacadas -->
                <h2 style="color:#e94560;font-size:18px;border-bottom:1px solid #333;padding-bottom:8px;">
                    🔥 OPORTUNIDADES DESTACADAS (Match &gt; 85)
                </h2>
                {high_match_html}

                <!-- Compositor -->
                {"<h2 style='color:#4ecca3;font-size:18px;border-bottom:1px solid #333;padding-bottom:8px;margin-top:30px;'>🎬 COMPOSITOR AUDIOVISUAL</h2>" + compositor_html if compositor_html else ""}

                <!-- Pianista -->
                {"<h2 style='color:#ffc107;font-size:18px;border-bottom:1px solid #333;padding-bottom:8px;margin-top:30px;'>🎹 OPORTUNIDADES COMO PIANISTA</h2>" + pianist_html if pianist_html else ""}

                <!-- Inteligencia Competitiva -->
                {f"<h2 style='color:#a855f7;font-size:18px;border-bottom:1px solid #333;padding-bottom:8px;margin-top:30px;'>📊 INTELIGENCIA COMPETITIVA</h2>{comp_intel_html}" if comp_intel_html else ""}
            </div>

            <!-- Footer -->
            <div style="background:#0a0a1a;padding:20px;text-align:center;border-top:1px solid #333;">
                <p style="color:#666;font-size:12px;margin:0;">
                    Scout Manager v1.0 · Rastreo automático cada {12} horas<br>
                    Próximo rastreo: {now.strftime('%H:%M')} + 12h
                </p>
            </div>
        </div>
    </body>
    </html>"""

    return html


def send_newsletter():
    """Build and send newsletter with unsent opportunities."""
    opportunities = get_unsent_opportunities("email")

    if not opportunities:
        logger.info("No new opportunities to send via email.")
        return False

    html = build_newsletter_html(opportunities)

    # Create email
    msg = MIMEMultipart("alternative")
    msg["Subject"] = f"🎯 Scout Manager — {len(opportunities)} oportunidades ({datetime.now().strftime('%d/%m/%Y')})"
    msg["From"] = f"Scout Manager <{GMAIL_USER}>"
    msg["To"] = ", ".join(EMAIL_RECIPIENTS)

    # Plain text fallback
    plain = f"Scout Manager: {len(opportunities)} nuevas oportunidades encontradas. Revisa tu correo HTML."
    msg.attach(MIMEText(plain, "plain"))
    msg.attach(MIMEText(html, "html"))

    # Send via Gmail SMTP
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_USER, EMAIL_RECIPIENTS, msg.as_string())

        logger.info(f"✉️  Newsletter sent to {len(EMAIL_RECIPIENTS)} recipients with {len(opportunities)} opportunities")

        # Mark as sent
        for opp in opportunities:
            mark_as_sent(opp["id"], "email")

        return True

    except smtplib.SMTPAuthenticationError as e:
        logger.error(f"Gmail authentication failed: {e}")
        logger.error("Check GMAIL_APP_PASSWORD in .env")
        return False
    except Exception as e:
        logger.error(f"Failed to send newsletter: {e}")
        return False


def send_test_email():
    """Send a test email to verify configuration."""
    html = """
    <div style="font-family:Arial;padding:20px;background:#0d1117;color:#e8e8e8;text-align:center;">
        <h1 style="color:#4ecca3;">✅ Scout Manager — Test Exitoso</h1>
        <p>Si estás leyendo esto, el sistema de newsletters está funcionando correctamente.</p>
        <p style="color:#e94560;">El Scout Manager comenzará a rastrear oportunidades para ti.</p>
        <p style="color:#888;font-size:12px;">Fecha: """ + datetime.now().isoformat() + """</p>
    </div>"""

    msg = MIMEMultipart("alternative")
    msg["Subject"] = "✅ Scout Manager — Test de Conexión"
    msg["From"] = f"Scout Manager <{GMAIL_USER}>"
    msg["To"] = ", ".join(EMAIL_RECIPIENTS)
    msg.attach(MIMEText(html, "html"))

    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
            server.sendmail(GMAIL_USER, EMAIL_RECIPIENTS, msg.as_string())
        logger.info("✅ Test email sent successfully!")
        return True
    except Exception as e:
        logger.error(f"❌ Test email failed: {e}")
        return False
