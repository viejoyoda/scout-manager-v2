"""
Scout Manager — AI Match Score Analyzer
Uses Gemini to evaluate opportunities against Jaime's profile.
Updated to use new google-genai SDK + gemini-2.5-flash.
"""
import json
import time
import logging
from typing import List, Optional

from config import GEMINI_API_KEY, CV_JAIME

logger = logging.getLogger("scout.analyzer")

# Models to try in order of preference (each has independent quota)
MODELS = ["gemini-1.5-flash", "gemini-2.0-flash", "gemini-1.5-flash-8b"]


def init_gemini():
    """Initialize Gemini API client."""
    if not GEMINI_API_KEY:
        logger.error("GEMINI_API_KEY not set! Match scoring disabled.")
        return None
    try:
        from google import genai
        client = genai.Client(api_key=GEMINI_API_KEY)
        return client
    except Exception as e:
        logger.error(f"Failed to initialize Gemini client: {e}")
        return None


def _call_gemini(client, prompt: str, model_idx: int = 0) -> Optional[str]:
    """Call Gemini with automatic model fallback on rate limits."""
    if model_idx >= len(MODELS):
        return None

    model_name = MODELS[model_idx]
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
        )
        return response.text.strip()
    except Exception as e:
        error_str = str(e)
        if "429" in error_str:
            logger.warning(f"Rate limited on {model_name}, waiting 10s before next model...")
            time.sleep(10)
            return _call_gemini(client, prompt, model_idx + 1)
        else:
            logger.warning(f"Gemini call failed ({model_name}): {error_str[:80]}")
            return None


def analyze_opportunity(client, opportunity: dict) -> dict:
    """
    Analyze a single opportunity against Jaime's CV.
    Returns the opportunity dict enriched with match_score, match_reason, etc.
    """
    if client is None:
        return _basic_match(opportunity)

    # Include contact info if available from source
    contact_ctx = ""
    ci = opportunity.get("contact_info", {})
    if ci:
        contact_ctx = f"""
═══ INFO DE CONTACTO CONOCIDA ═══
Empresa: {ci.get('company', 'N/A')}
País: {ci.get('country', 'N/A')}
CEO/Director: {ci.get('ceo', 'No disponible')}
Web: {ci.get('website', 'N/A')}
Conocidos por: {ci.get('known_for', 'N/A')}
"""

    prompt = f"""Eres el Manager de Carrera del compositor audiovisual Jaime Ramos, con experiencia en Chile, Italia y UK.
Tu trabajo es analizar TODAS las señales de la industria e identificar oportunidades ACCIONABLES.

═══ PERFIL DEL TALENTO ═══
{CV_JAIME}

═══ ITEM ENCONTRADO ═══
Título: {opportunity.get('title', 'Sin título')}
Fuente: {opportunity.get('source', 'Desconocida')}
Productor/Fuente LATAM: {opportunity.get('producer_name', 'N/A')}
Descripción: {opportunity.get('description', 'Sin descripción')}
URL: {opportunity.get('source_url', '')}
{contact_ctx}

═══ TIPOS DE OPORTUNIDAD QUE BUSCAMOS ═══
Analiza si este item representa alguna de estas señales:

A) CONVOCATORIA DIRECTA: Fondo público (Fondart, CNTV, Ibermedia), concurso de composición, vacante de compositor.
   → Score: 85-100
B) PROYECTO NUEVO: Una productora se adjudicó un proyecto, anunció una película/serie/animación nueva, o entró en pre-producción.
   → Score: 70-90 (podrían necesitar compositor)
C) ALIANZA/COPRODUCCIÓN: Dos productoras anunciaron una alianza, una coproducción internacional, un acuerdo de distribución.
   → Score: 65-85 (señal de proyectos por venir)
D) SEÑAL DE MERCADO: Una productora ganó un premio, recibió financiamiento, se expandió.
   → Score: 50-70 (contactar proactivamente)
E) IRRELEVANTE: Noticia sin acción posible, artículo de opinión, lanzamiento de soundtrack ya terminado.
   → Score: 0

REGLAS:
- Prioriza productoras LATAM (Chile, Argentina, Colombia, México)
- Ignora trabajos sin pago
- Si es un proyecto nuevo de una productora, INVESTIGA quién lidera y cómo contactarlos
- Las noticias de "se adjudicó un fondo" = oportunidad alta (el proyecto necesitará compositor)

Responde SOLO con un JSON válido (sin markdown, sin ```):
{{
    "is_opportunity": true/false,
    "opportunity_type": "convocatoria/proyecto_nuevo/alianza/señal_mercado/irrelevante",
    "match_score": 0-100,
    "match_reason": "POR QUÉ es una oportunidad concreta para Jaime (sé específico)",
    "action_recommended": "Qué debería hacer Jaime concretamente (ej: 'Contactar a X persona', 'Postular antes del Y')",
    "project_type": "Largometraje/Serie TV/Videojuego/Animación/Documental/Concurso/Fondo Público/etc.",
    "organization": "nombre de la productora u organismo",
    "organization_website": "URL del sitio web si está disponible",
    "key_person": "nombre del director, productor, o persona clave para contactar",
    "key_person_role": "cargo de esa persona",
    "country": "país o países involucrados",
    "deadline": "fecha límite si se menciona, o 'No especificado'",
    "urgency": "high/medium/low",
    "category": "compositor/pianista/ambos",
    "is_paid": true/false
}}
"""

    text = _call_gemini(client, prompt)

    if text is None:
        result = _basic_match(opportunity)
        result["_rate_limited"] = True
        return result

    try:
        # Clean potential markdown wrapping
        if text.startswith("```"):
            text = text.split("\n", 1)[1] if "\n" in text else text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        analysis = json.loads(text)

        opportunity["match_score"] = analysis.get("match_score", 0)
        opportunity["match_reason"] = analysis.get("match_reason", "")
        opportunity["opportunity_type"] = analysis.get("opportunity_type", "")
        opportunity["action_recommended"] = analysis.get("action_recommended", "")
        opportunity["project_type"] = analysis.get("project_type", "")
        opportunity["organization"] = analysis.get("organization", "")
        opportunity["organization_website"] = analysis.get("organization_website", "")
        opportunity["key_person"] = analysis.get("key_person", "")
        opportunity["key_person_role"] = analysis.get("key_person_role", "")
        opportunity["country"] = analysis.get("country", "")
        opportunity["deadline"] = analysis.get("deadline", "")
        opportunity["urgency"] = analysis.get("urgency", "normal")
        opportunity["category"] = analysis.get("category", "compositor")
        opportunity["is_paid"] = 1 if analysis.get("is_paid", True) else 0

        return opportunity

    except (json.JSONDecodeError, Exception) as e:
        logger.warning(f"JSON parse failed for '{opportunity.get('title', '')[:50]}': {e}")
        return _basic_match(opportunity)


def analyze_batch(opportunities: List[dict]) -> List[dict]:
    """Analyze a batch of opportunities, filtering out irrelevant ones."""
    client = init_gemini()
    analyzed = []
    use_fallback = False

    logger.info(f"Analyzing {len(opportunities)} raw opportunities with AI...")

    for i, opp in enumerate(opportunities):
        if use_fallback:
            result = _basic_match(opp)
        else:
            result = analyze_opportunity(client, opp)
            if result.get("_rate_limited"):
                use_fallback = True
                logger.warning("All model quotas exhausted, switching to keyword-based analysis")

        score = result.get("match_score", 0)
        is_paid = result.get("is_paid", 1)

        if score >= 70 and is_paid:
            analyzed.append(result)
            logger.info(
                f"  ★ [{score}/100] {result.get('title', '')[:60]} "
                f"({result.get('category', 'N/A')})"
            )
        elif score > 0:
            logger.debug(
                f"  · [{score}/100] Filtered: {result.get('title', '')[:60]}"
            )

        # Rate limit: gentle pacing
        if not use_fallback:
            # Free tier of Gemini has low RPM. 
            # With 70+ items, we need to be very patient.
            time.sleep(5)

    logger.info(f"Analysis complete: {len(analyzed)} qualified opportunities")
    return analyzed


def _basic_match(opportunity: dict) -> dict:
    """Fallback keyword-based matching when Gemini is unavailable."""
    text = f"{opportunity.get('title', '')} {opportunity.get('description', '')}".lower()

    score = 0
    reasons = []

    # High-value keywords
    high_kw = ["composer", "compositor", "film score", "banda sonora",
               "sound design", "diseño sonoro", "scoring", "soundtrack"]
    for kw in high_kw:
        if kw in text:
            score += 15
            reasons.append(kw)

    # Medium-value
    med_kw = ["animation", "animación", "documentary", "documental",
              "video game", "videojuego", "pianist", "pianista", "tv series"]
    for kw in med_kw:
        if kw in text:
            score += 10
            reasons.append(kw)

    # Negative signals (unpaid)
    neg_kw = ["unpaid", "volunteer", "free", "no budget", "deferred",
              "sin pago", "gratis", "sin presupuesto"]
    for kw in neg_kw:
        if kw in text:
            opportunity["is_paid"] = 0
            score = 0
            break

    opportunity["match_score"] = min(score, 100)
    opportunity["match_reason"] = f"Keywords: {', '.join(reasons[:5])}" if reasons else "Low relevance"
    return opportunity
