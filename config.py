"""
Scout Manager — Configuration
Loads environment variables and defines constants.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Gmail ──────────────────────────────────────────────
GMAIL_USER = os.getenv("GMAIL_USER", "jaimeramosp@gmail.com")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD", "")
EMAIL_RECIPIENTS = os.getenv("EMAIL_RECIPIENTS", "").split(",")

# ── Gemini AI ──────────────────────────────────────────
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# ── Telegram ───────────────────────────────────────────
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

# ── Scout Settings ─────────────────────────────────────
SCRAPE_INTERVAL_HOURS = int(os.getenv("SCRAPE_INTERVAL_HOURS", "12"))
MIN_MATCH_SCORE = int(os.getenv("MIN_MATCH_SCORE", "70"))
ALERT_MATCH_SCORE = int(os.getenv("ALERT_MATCH_SCORE", "85"))

# ── Database ───────────────────────────────────────────
DB_PATH = os.path.join(os.path.dirname(__file__), "scout_manager.db")

# ── CV de Jaime Ramos (perfil del talento) ─────────────
CV_JAIME = """
NOMBRE: JAIME ANDRÉS RAMOS PÉREZ
CONTACTO: (+569) 6918 2201 | jaimeramosp@gmail.com | jramosmediacomposer@gmail.com
UBICACIÓN: Ñuñoa, Santiago, Chile (Disponible para trabajo remoto e internacional)

RESUMEN PROFESIONAL:
Compositor Audiovisual y Diseñador de Sonido con formación en Chile, Reino Unido e Italia. Especialista en bandas sonoras inmersivas para Cine (ficción, documental, terror, sci-fi), Animación, Publicidad y Videojuegos. Pianista profesional con experiencia en giras internacionales y cruceros de expedición.

FORMACIÓN ACADÉMICA DESTACADA:
- Magíster en Composición de Música para Film y TV, University of Bristol, Reino Unido (2014)
- Bachelor of Arts en Música y Nuevas Tecnologías, Conservatorio L. Cherubini, Florencia, Italia (2013)
- Especialista en Arreglos y Composición en Música Popular, Escuela Moderna de Música, Chile (2007)
- Estudios de Piano Clásico (1979-2008)

EXPERIENCIA CLAVE:
1. AUDIOVISUAL (Cine, TV y Animación):
   - Series de Animación: Sibioyas, Alonso y Cachudito, Dimensión Cartoon (Compositor y Sound Designer).
   - Cortometrajes: Gaspar, Homage, Doomsday, Lente-Máscara (Banda sonora original).
   - Documentales: Tomorrow's People, Archivo ZONAGLO.
   - Videojuegos: Space Rift (Compositor y Sound Design).
2. PIANISTA PROFESIONAL:
   - Cruceros: Pianista en el MS Roald Amundsen (Antártica/Hurtigruten).
   - Vanguardia: Pianista de MediaBanda (Chile/Internacional). Giras por Europa y Chile.
3. ACADÉMICA:
   - Profesor de Composición para Cine y Medios en UNIACC y Projazz. Experto en supervisar colaboraciones entre música y cine.

IDIOMAS: Español (Nativo), Inglés (Nivel profesional / Magíster en UK), Italiano (Nivel profesional / Grado en Italia).

FORTALEZAS ESTRATÉGICAS:
- Capacidad para articular lenguajes musicales doctos y populares.
- Especialista en narrativas sonoras inmersivas y tecnologías musicales de vanguardia.
- Sólida red de contactos en Chile, UK e Italia.
- Experto en el sistema de fondos de cultura chilenos y fondos internacionales (Ibermedia).
- Versatilidad 70% Compositor Audiovisual / 30% Pianista Profesional.
"""

# ── Keywords para búsqueda multilingüe ─────────────────
SEARCH_KEYWORDS = {
    "compositor_audiovisual": {
        "en": [
            "film composer wanted", "seeking composer for film",
            "music composer for movie", "score composer needed",
            "film scoring opportunity", "composer for short film",
            "TV series composer", "animation composer needed",
            "game composer wanted", "video game music composer",
            "documentary composer", "sound designer composer",
            "film music competition", "scoring competition",
            "call for composers", "composer residency",
        ],
        "es": [
            "compositor para cine", "se busca compositor",
            "compositor banda sonora", "compositor para película",
            "compositor para serie", "compositor para animación",
            "compositor para videojuego", "concurso composición musical",
            "convocatoria compositor", "música para cine",
            "diseñador sonoro", "compositor audiovisual",
        ],
        "fr": [
            "compositeur film recherché", "compositeur musique de film",
            "concours composition musicale", "compositeur jeu vidéo",
        ],
        "de": [
            "Filmkomponist gesucht", "Komponist für Film",
            "Filmmusik Wettbewerb", "Spielekomponist gesucht",
        ],
        "ja": [
            "映画音楽 作曲家 募集", "ゲーム音楽 作曲", "作曲コンテスト",
        ],
        "ko": [
            "영화음악 작곡가 모집", "게임음악 작곡가", "작곡 콘테스트",
        ],
    },
    "pianista": {
        "en": [
            "pianist wanted", "session pianist needed",
            "cruise ship pianist", "pianist for recording",
            "piano player for event", "classical pianist gig",
        ],
        "es": [
            "pianista para evento", "se busca pianista",
            "pianista sesionista", "pianista para grabación",
            "pianista crucero",
        ],
    },
}
