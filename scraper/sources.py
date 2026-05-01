"""
Scout Manager — Scraper Source Definitions
Focused on ACTIONABLE opportunities: convocatorias, fondos, productoras LATAM,
concursos internacionales, y señales de oportunidad en noticias de la industria.
"""

# ══════════════════════════════════════════════════════════
# 1. FONDOS Y CONVOCATORIAS (Chile + LATAM)
# ══════════════════════════════════════════════════════════
INSTITUTIONAL_SOURCES = [
    {
        "name": "Fondos de Cultura Chile",
        "url": "https://www.fondosdecultura.cl",
        "category": "fondos",
        "priority": "critical",
        "language": "es",
    },
    {
        "name": "CNTV Chile - Fondos",
        "url": "https://www.cntv.cl/fondos/",
        "category": "fondos",
        "priority": "critical",
        "language": "es",
    },
    {
        "name": "CORFO Audiovisual",
        "url": "https://www.corfo.cl",
        "category": "fondos",
        "priority": "high",
        "language": "es",
    },
    {
        "name": "INCAA Argentina - Convocatorias",
        "url": "https://www.incaa.gob.ar",
        "category": "fondos",
        "priority": "high",
        "language": "es",
    },
    {
        "name": "IMCINE México",
        "url": "https://www.imcine.gob.mx",
        "category": "fondos",
        "priority": "medium",
        "language": "es",
    },
    {
        "name": "Programa Ibermedia",
        "url": "https://www.programaibermedia.com",
        "category": "fondos",
        "priority": "high",
        "language": "es",
    },
]

# ══════════════════════════════════════════════════════════
# 2. PRODUCTORAS AUDIOVISUALES LATAM (Noticias = Señales)
# ══════════════════════════════════════════════════════════
LATAM_PRODUCERS = [
    # Chile
    {
        "name": "Fábula (Chile)",
        "url": "https://fabula.cl",
        "category": "productora",
        "priority": "critical",
        "language": "es",
        "contact_info": {
            "company": "Fábula",
            "country": "Chile",
            "ceo": "Juan de Dios Larraín, Pablo Larraín",
            "website": "https://fabula.cl",
            "known_for": "Una Mujer Fantástica, Spencer, El Conde, El Club",
        },
    },
    {
        "name": "CinemaChile",
        "url": "https://cinemachile.cl/es/noticias/",
        "category": "noticias_industria",
        "priority": "critical",
        "language": "es",
    },
    {
        "name": "Parox (Chile)",
        "url": "https://www.parox.cl",
        "category": "productora",
        "priority": "high",
        "language": "es",
        "contact_info": {
            "company": "Parox",
            "country": "Chile",
            "website": "https://www.parox.cl",
        },
    },
    {
        "name": "Aplaplac (Chile)",
        "url": "https://www.aplaplac.cl",
        "category": "productora",
        "priority": "high",
        "language": "es",
        "contact_info": {
            "company": "Aplaplac",
            "country": "Chile",
            "known_for": "31 Minutos",
        },
    },
    {
        "name": "Punkrobot Studio (Chile)",
        "url": "https://www.punkrobot.cl",
        "category": "animacion",
        "priority": "critical",
        "language": "es",
        "contact_info": {
            "company": "Punkrobot Studio",
            "country": "Chile",
            "ceo": "Patricio Escala, Gabriel Osorio",
            "website": "https://www.punkrobot.cl",
            "known_for": "Historia de un Oso (Oscar), Bestia",
        },
    },
    {
        "name": "Zumbástico Studios (Chile)",
        "url": "https://www.zumbastico.com",
        "category": "animacion",
        "priority": "high",
        "language": "es",
        "contact_info": {
            "company": "Zumbástico Studios",
            "country": "Chile",
            "website": "https://www.zumbastico.com",
            "known_for": "Animación infantil, series TV",
        },
    },
    {
        "name": "Gecko Animación (Chile)",
        "url": "https://www.geckoanimacion.cl",
        "category": "animacion",
        "priority": "critical",
        "language": "es",
        "contact_info": {
            "company": "Gecko Animación",
            "country": "Chile",
            "website": "https://www.geckoanimacion.cl",
            "known_for": "Sibioyas, Alonso y Cachudito (Jaime ya trabajó con ellos)",
        },
    },
    # Argentina
    {
        "name": "El Deseo (Argentina/España)",
        "url": "https://www.eldeseo.es",
        "category": "productora",
        "priority": "medium",
        "language": "es",
        "contact_info": {
            "company": "El Deseo",
            "country": "Argentina/España",
            "ceo": "Pedro Almodóvar, Agustín Almodóvar",
        },
    },
    {
        "name": "Rizoma Films (Argentina)",
        "url": "https://www.rizomafilms.com",
        "category": "productora",
        "priority": "high",
        "language": "es",
    },
    {
        "name": "Rei Cine (Argentina)",
        "url": "https://www.reicine.com.ar",
        "category": "productora",
        "priority": "high",
        "language": "es",
    },
    # Colombia
    {
        "name": "Dynamo Producciones (Colombia)",
        "url": "https://www.dynamoproducciones.com",
        "category": "productora",
        "priority": "medium",
        "language": "es",
    },
    # México
    {
        "name": "Canana Films (México)",
        "url": "https://canana.net",
        "category": "productora",
        "priority": "medium",
        "language": "es",
    },
]

# ══════════════════════════════════════════════════════════
# 3. NEWS SOURCES (Industry intelligence)
# ══════════════════════════════════════════════════════════
RSS_SOURCES = [
    {
        "name": "Film Music Reporter",
        "url": "https://filmmusicreporter.com/feed/",
        "category": "noticias_industria",
        "priority": "high",
        "language": "en",
    },
    {
        "name": "Variety - Film News",
        "url": "https://variety.com/feed/",
        "category": "noticias_industria",
        "priority": "medium",
        "language": "en",
    },
]

# ══════════════════════════════════════════════════════════
# 4. GOOGLE SEARCH QUERIES (Targeted)
# ══════════════════════════════════════════════════════════
GOOGLE_SEARCH_QUERIES = [
    # Fondos Chile (CRITICAL)
    '"fondos de cultura" "convocatoria" "música" 2026',
    '"fondo audiovisual" chile convocatoria 2026',
    '"fondo de la música" chile convocatoria 2026',
    '"CNTV" "fondo" convocatoria 2026',
    'site:fondosdecultura.cl convocatoria',

    # Productoras Chile - nuevos proyectos
    '"Fábula" nuevo proyecto OR película OR serie 2026',
    '"Punkrobot" proyecto OR animación OR producción 2026',
    'productora chilena nuevo proyecto audiovisual 2026',
    '"CinemaChile" producción OR coproducción 2026',
    'coproducción chile argentina OR colombia película 2026',

    # Oportunidades concretas LATAM
    '"compositor" OR "música original" convocatoria película latinoamericana',
    '"banda sonora" proyecto latinoamericano 2026',
    '"se busca compositor" OR "buscamos compositor" cine',
    '"convocatoria" "composición musical" cine OR audiovisual',

    # Concursos internacionales
    '"film scoring competition" 2026 deadline',
    '"composer competition" OR "scoring contest" 2026 open',
    '"score relief" OR "oticons" OR "IFMC" 2026 competition',

    # Pianista
    '"pianist" "cruise ship" OR "expedition" hiring 2026',
    '"pianista" "crucero" contratación 2026',

    # Animación LATAM
    'estudio animación chile OR argentina nuevo proyecto 2026',
    '"animación" "chile" producción serie 2026',

    # Ibermedia y coproducciones
    '"Ibermedia" convocatoria 2026',
    '"coproducción iberoamericana" audiovisual 2026',
]

# ══════════════════════════════════════════════════════════
# 5. X (TWITTER) ACCOUNTS TO MONITOR
# ══════════════════════════════════════════════════════════
X_TWITTER_QUERIES = [
    # These are searched via Google with site:x.com
    'site:x.com "compositor" OR "composer" "seeking" OR "buscamos" OR "needed"',
    'site:x.com "CinemaChile" OR "fondosdecultura" nuevo OR convocatoria',
    'site:x.com "film composer" hiring OR "open call"',
    'site:x.com "Punkrobot" OR "Fábula" OR "fabula" proyecto OR producción',
]

# ══════════════════════════════════════════════════════════
# 6. JOB BOARDS AND COMPETITIONS
# ══════════════════════════════════════════════════════════
WEB_SOURCES = [
    {
        "name": "SoundBetter - Composers",
        "url": "https://soundbetter.com/jobs",
        "category": "compositor",
        "priority": "medium",
        "language": "en",
        "selectors": {
            "listing": ".job-card, .listing, article",
            "title": "h2, h3, .job-title",
            "link": "a",
        },
    },
]

# ══════════════════════════════════════════════════════════
# 7. REDDIT (if accessible)
# ══════════════════════════════════════════════════════════
REDDIT_SOURCES = [
    {
        "name": "r/composer",
        "url": "https://www.reddit.com/r/composer/new/.json",
        "keywords": ["hiring", "looking for", "composer wanted", "paid opportunity",
                     "film project", "game project", "scoring"],
    },
    {
        "name": "r/filmmakers",
        "url": "https://www.reddit.com/r/Filmmakers/new/.json",
        "keywords": ["composer", "music", "score", "soundtrack", "sound design"],
    },
]

# ══════════════════════════════════════════════════════════
# 8. RECURRING COMPETITIONS (Calendar tracking)
# ══════════════════════════════════════════════════════════
RECURRING_COMPETITIONS = [
    {
        "name": "Fondo de la Música Chile",
        "website": "https://www.fondosdecultura.cl",
        "frequency": "annual",
        "typical_deadline": "Mayo-Junio",
    },
    {
        "name": "Fondo Audiovisual Chile",
        "website": "https://www.fondosdecultura.cl",
        "frequency": "annual",
        "typical_deadline": "Varía por línea",
    },
    {
        "name": "CNTV Fondo de Fomento",
        "website": "https://www.cntv.cl/fondos/",
        "frequency": "annual",
        "typical_deadline": "Varía",
    },
    {
        "name": "Ibermedia - Coproducción",
        "website": "https://www.programaibermedia.com",
        "frequency": "annual",
        "typical_deadline": "Varía por convocatoria",
    },
    {
        "name": "Score Relief",
        "website": "https://www.thecuetube.com/score-relief",
        "frequency": "annual",
        "typical_deadline": "June-July",
    },
    {
        "name": "International Film Music Competition (IFMC)",
        "website": "https://www.filmusiccompetition.com",
        "frequency": "annual",
        "typical_deadline": "September",
    },
    {
        "name": "Oticons Faculty Film Music Competition",
        "website": "https://www.oticons.com",
        "frequency": "annual",
        "typical_deadline": "varies",
    },
    {
        "name": "Zurich Film Festival Score Competition",
        "website": "https://zff.com",
        "frequency": "annual",
        "typical_deadline": "August",
    },
    {
        "name": "BAFTA/BFI Film Music Mentorship",
        "website": "https://www.bafta.org",
        "frequency": "annual",
        "typical_deadline": "March-April",
    },
    {
        "name": "Fondart Chile",
        "website": "https://www.fondosdecultura.cl",
        "frequency": "annual",
        "typical_deadline": "Varía",
    },
]
