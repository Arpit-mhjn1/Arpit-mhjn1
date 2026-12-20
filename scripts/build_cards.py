"""Render animated, font-subsetted SVG cards for Arpit-mhjn1's GitHub profile README."""

from __future__ import annotations

import base64
import datetime as dt
import html
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT_DIR / "data" / "contributions.json"
FONTS_DIR = ROOT_DIR / "assets" / "fonts"
PORTRAIT_PATH = ROOT_DIR / "assets" / "portrait.png"
CARDS_DIR = ROOT_DIR / "cards"

STATIC_MODE = os.getenv("STATIC", "0") == "1"

# Exact Lunar & Starlight palette from https://arpit-mhjn1.github.io/arpit-portfolio/
PALETTE = {
    "bg": "#09090b",
    "card": "#0d1322",
    "card_elevated": "#0f172a",
    "border": "#1e293b",
    "border_light": "rgba(255, 255, 255, 0.10)",
    "text": "#f8fafc",
    "text_secondary": "#cbd5e1",
    "text_muted": "#94a3b8",
    "primary": "#e0f2fe",
    "cyan": "#22d3ee",
    "sky": "#38bdf8",
    "emerald": "#10b981",
    "purple": "#a855f7",
    "violet": "#c084fc",
    "gold": "#fbbf24",
    "rose": "#fb7185",
}

FONT_FILES = {
    "outfit_bold": ("Outfit", 700, FONTS_DIR / "Outfit-Bold.ttf", "normal"),
    "outfit_extrabold": ("Outfit", 800, FONTS_DIR / "Outfit-ExtraBold.ttf", "normal"),
    "jakarta_regular": ("Plus Jakarta Sans", 400, FONTS_DIR / "PlusJakartaSans-Regular.ttf", "normal"),
    "jakarta_semibold": ("Plus Jakarta Sans", 600, FONTS_DIR / "PlusJakartaSans-SemiBold.ttf", "normal"),
    "cormorant_italic": ("Cormorant Garamond", 500, FONTS_DIR / "CormorantGaramond-Italic.ttf", "italic"),
    "cormorant_semibold": ("Cormorant Garamond", 600, FONTS_DIR / "CormorantGaramond-SemiBold.ttf", "normal"),
}

FEATURED_CARDS = [
    {
        "repo": "clear-speak",
        "filename": "repo-clear-speak.svg",
        "title": "ClearSpeak",
        "status": "Live on Vercel",
        "is_live": True,
        "accent": "#22d3ee",
        "pill_bg": "#083344",
        "pill_text": "#a5f3fc",
        "desc": "Real-time Indian Sign Language (ISL) translator powered by MediaPipe and AI via webcam.",
        "tags": ["Computer Vision", "MediaPipe", "Groq Llama 3"],
    },
    {
        "repo": "ai-research-platform",
        "filename": "repo-ai-research-platform.svg",
        "title": "Docly",
        "status": "Open Source",
        "is_live": False,
        "accent": "#a855f7",
        "pill_bg": "#2e1065",
        "pill_text": "#d8b4fe",
        "desc": "SaaS RAG & AI document intelligence platform with FastAPI, Qdrant, pgvector, and Next.js 15.",
        "tags": ["RAG & LLM", "FastAPI", "Next.js 15"],
    },
    {
        "repo": "crimsonvault",
        "filename": "repo-crimsonvault.svg",
        "title": "CrimsonVault",
        "status": "Live on Vercel",
        "is_live": True,
        "accent": "#34d399",
        "pill_bg": "#022c22",
        "pill_text": "#a7f3d0",
        "desc": "Enterprise loan application platform streamlining processing, eligibility checks, and approvals.",
        "tags": ["Java", "Spring Boot", "MySQL"],
        "meta_fallback": "Live Deployment  •  Java / Spring Boot",
    },
    {
        "repo": "ai-interview-coach",
        "filename": "repo-ai-interview-coach.svg",
        "title": "AI Interview Coach",
        "status": "Live App",
        "is_live": True,
        "accent": "#c084fc",
        "pill_bg": "#2e1065",
        "pill_text": "#e9d5ff",
        "desc": "Adaptive mock interview coach utilizing Groq Llama 3 and LangChain for role-specific feedback.",
        "tags": ["LangChain", "Groq Llama 3", "Streamlit"],
    },
    {
        "repo": "edc-event-manager",
        "filename": "repo-edc-event-manager.svg",
        "title": "CampusSync",
        "status": "Live on Render",
        "is_live": True,
        "accent": "#fbbf24",
        "pill_bg": "#451a03",
        "pill_text": "#fde68a",
        "desc": "Full-stack campus event & ticketing platform serving 1,000+ active participants at 99.9% uptime.",
        "tags": ["React.js", "PostgreSQL", "Render"],
    },
    {
        "repo": "dropix",
        "filename": "repo-dropix.svg",
        "title": "Dropix Cloud",
        "status": "Live on Render",
        "is_live": True,
        "accent": "#fb7185",
        "pill_bg": "#4c0519",
        "pill_text": "#fecdd3",
        "desc": "Full-stack cloud file-sharing platform with JWT authentication, 5GB quotas, and SendGrid.",
        "tags": ["FastAPI", "React.js", "JWT Auth"],
    },
    {
        "repo": "algerian-forest-fire-prediction",
        "filename": "repo-algerian-forest-fire-prediction.svg",
        "title": "Forest Fire Prediction",
        "status": "Live App",
        "is_live": True,
        "accent": "#2dd4bf",
        "pill_bg": "#042f2e",
        "pill_text": "#99f6e4",
        "desc": "Scikit-Learn ML pipeline analyzing meteorological data to predict forest fire risks live.",
        "tags": ["Scikit-Learn", "Random Forest", "Flask"],
    },
    {
        "repo": "design-hub",
        "filename": "repo-design-hub.svg",
        "title": "Design Hub",
        "status": "Live Site",
        "is_live": True,
        "accent": "#fbbf24",
        "pill_bg": "#451a03",
        "pill_text": "#fde68a",
        "desc": "Creative platform for showcasing visual portfolios, brand assets, and AI-assisted web design.",
        "tags": ["UI/UX", "Canva", "Responsive Web"],
        "meta_fallback": "Live Website  •  UI/UX Design",
    },
    {
        "repo": "News-Application",
        "filename": "repo-news-application.svg",
        "title": "News Application",
        "status": "Open Source",
        "is_live": False,
        "accent": "#60a5fa",
        "pill_bg": "#172554",
        "pill_text": "#bfdbfe",
        "desc": "Real-time Android news aggregator fetching global headlines dynamically via RESTful NewsAPI.",
        "tags": ["Java", "Android", "REST APIs"],
    },
    {
        "repo": "stock-price-prediction",
        "filename": "repo-stock-price-prediction.svg",
        "title": "Stock Prediction",
        "status": "Open Source",
        "is_live": False,
        "accent": "#fb923c",
        "pill_bg": "#431407",
        "pill_text": "#fed7aa",
        "desc": "Analytical ML pipeline forecasting market trends on 11,000+ historical price points (R² = 0.99).",
        "tags": ["Data Science", "Pandas", "Scikit-Learn"],
    },
    {
        "repo": "movie-rating-prediction",
        "filename": "repo-movie-rating-prediction.svg",
        "title": "Movie Rating Prediction",
        "status": "Open Source",
        "is_live": False,
        "accent": "#f43f5e",
        "pill_bg": "#4c0519",
        "pill_text": "#fecdd3",
        "desc": "Supervised Random Forest regression pipeline predicting user ratings across 100K+ MovieLens rows.",
        "tags": ["Machine Learning", "Python", "Random Forest"],
    },
    {
        "repo": "Library-Management-System",
        "filename": "repo-library-management-system.svg",
        "title": "Library Management System",
        "status": "Open Source",
        "is_live": False,
        "accent": "#e879f9",
        "pill_bg": "#4a044e",
        "pill_text": "#f5d0fe",
        "desc": "Streamlined web application to manage library inventory, track borrowings, and streamline workflows.",
        "tags": ["HTML/CSS", "JavaScript", "Web App"],
    },
    {
        "repo": "arpit-portfolio",
        "filename": "repo-arpit-portfolio.svg",
        "title": "Personal Portfolio",
        "status": "Live Site",
        "is_live": True,
        "accent": "#22d3ee",
        "pill_bg": "#083344",
        "pill_text": "#a5f3fc",
        "desc": "Editorial space-themed portfolio featuring custom physics, 360° avatar, and interactive showcase.",
        "tags": ["HTML5", "CSS3", "JavaScript"],
    },
]

EXPERIENCE_ITEMS = [
    {
        "role": "Python Development Intern",
        "org": "Cognifyz Technologies  •  Internship",
        "dates": "Nov 2026 – Present",
        "location": "Remote",
        "is_live": True,
        "accent": "#22d3ee",
        "skills": ["Python", "Automation"],
    },
    {
        "role": "President",
        "org": "Entrepreneurship Development Cell, AGC  •  Leadership",
        "dates": "Jan 2024 – Present",
        "location": "AGC Campus",
        "is_live": True,
        "accent": "#fbbf24",
        "skills": ["Leadership", "Entrepreneurship"],
    },
    {
        "role": "Artificial Intelligence Intern",
        "org": "Codec Technologies India  •  Internship",
        "dates": "Aug 2026 – Sep 2026",
        "location": "Remote",
        "is_live": False,
        "accent": "#c084fc",
        "skills": ["Deep Learning", "Agentic AI", "NLP"],
    },
    {
        "role": "Campus Ambassador",
        "org": "Pregrad  •  Internship",
        "dates": "Jun 2024 – Jul 2024",
        "location": "Remote",
        "is_live": False,
        "accent": "#34d399",
        "skills": ["Leadership", "Communication"],
    },
]

ACHIEVEMENT_ITEMS = [
    {
        "rank": "GOLD MEDALIST",
        "title": "IKGPTU Youth Festival — Quiz & Literary",
        "org": "I.K. Gujral Punjab Technical University",
        "accent": "#fbbf24",
        "pill_bg": "#451a03",
        "pill_text": "#fde68a",
    },
    {
        "rank": "1ST POSITION",
        "title": "Innovative Idea Clash Event 3.0",
        "org": "Entrepreneurship Development Cell, AGC",
        "accent": "#fbbf24",
        "pill_bg": "#451a03",
        "pill_text": "#fde68a",
    },
    {
        "rank": "1ST POSITION",
        "title": "ACES Technical Discussion",
        "org": "Dept. of CSE • Amritsar Group of Colleges",
        "accent": "#22d3ee",
        "pill_bg": "#083344",
        "pill_text": "#a5f3fc",
    },
    {
        "rank": "LEADERSHIP HONOR",
        "title": "World's Entrepreneurship Day Award",
        "org": "Amritsar Group of Colleges • EDC",
        "accent": "#a855f7",
        "pill_bg": "#2e1065",
        "pill_text": "#d8b4fe",
    },
    {
        "rank": "SPEAKER • 2026",
        "title": "AI Summit 2026 & EDC Startup Talks",
        "org": "Sovereign LLMs & Innovation Sessions",
        "accent": "#38bdf8",
        "pill_bg": "#0c4a6e",
        "pill_text": "#bae6fd",
    },
    {
        "rank": "3RD POSITION",
        "title": "Viksit Bharat @ 2047 & SLC Quiz",
        "org": "Pallas Athena Cultural Society & SLC, AGC",
        "accent": "#34d399",
        "pill_bg": "#022c22",
        "pill_text": "#a7f3d0",
    },
]

SKILL_GROUPS = [
    {
        "category": "PROGRAMMING LANGUAGES",
        "accent": "#22d3ee",
        "pill_bg": "#083344",
        "pill_text": "#a5f3fc",
        "items": ["Python", "JavaScript", "TypeScript", "Java", "C++", "SQL"],
    },
    {
        "category": "WEB & BACKEND DEVELOPMENT",
        "accent": "#38bdf8",
        "pill_bg": "#0c4a6e",
        "pill_text": "#bae6fd",
        "items": ["FastAPI", "Flask", "React.js", "Node.js", "RESTful APIs", "HTML5", "CSS3", "Tailwind CSS", "Celery"],
    },
    {
        "category": "AI & MACHINE LEARNING",
        "accent": "#a855f7",
        "pill_bg": "#2e1065",
        "pill_text": "#d8b4fe",
        "items": ["Generative AI", "LLMs (Groq, LlamaIndex, LangChain)", "RAG Pipelines", "Vector Search (Qdrant)", "NLP", "Scikit-learn"],
    },
    {
        "category": "DATABASES, TOOLS & CLOUD",
        "accent": "#34d399",
        "pill_bg": "#022c22",
        "pill_text": "#a7f3d0",
        "items": ["PostgreSQL", "MySQL", "Redis", "Qdrant", "Docker", "Docker Compose", "Git", "GitHub", "Postman", "Render"],
    },
    {
        "category": "CORE COMPUTER SCIENCE",
        "accent": "#fbbf24",
        "pill_bg": "#451a03",
        "pill_text": "#fde68a",
        "items": ["Data Structures & Algorithms (DSA)", "Object-Oriented Programming (OOP)", "DBMS", "Problem Solving"],
    },
]

_FONT_CACHE: dict[tuple[str, str], str] = {}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def estimate_text_px(text: str, font_size: float) -> float:
    """Estimate proportional text width in pixels for cleaner pill/badge sizing."""
    narrow = set("ijlftI1|•·.,:;! ")
    wide = set("MWmw@%#&")
    units = 0.0
    for ch in text:
        if ch in narrow:
            units += 0.34
        elif ch in wide:
            units += 0.78
        elif ch.isupper():
            units += 0.64
        else:
            units += 0.54
    return units * font_size


def run_pyftsubset_woff(font_path: Path, text: str) -> str:
    """Subset a TTF font to the exact characters used and return a base64 WOFF data URI."""
    chars = "".join(sorted(set(text) | {" "}))
    cache_key = (str(font_path), chars)
    if cache_key in _FONT_CACHE:
        return _FONT_CACHE[cache_key]

    pyftsubset_bin = shutil.which("pyftsubset")
    cmd_prefix = [pyftsubset_bin] if pyftsubset_bin else [sys.executable, "-m", "fontTools.subset"]

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        text_file = tmp / "chars.txt"
        out_woff = tmp / "subset.woff"
        text_file.write_text(chars, encoding="utf-8")

        cmd = [
            *cmd_prefix,
            str(font_path),
            f"--text-file={text_file}",
            "--flavor=woff",
            "--no-hinting",
            "--desubroutinize",
            f"--output-file={out_woff}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        encoded = base64.b64encode(out_woff.read_bytes()).decode("ascii")

    data_uri = f"data:font/woff;base64,{encoded}"
    _FONT_CACHE[cache_key] = data_uri
    return data_uri


def build_font_face_css(used_fonts: dict[str, str]) -> str:
    """Build inline @font-face CSS blocks from subsetted base64 WOFF data URIs."""
    blocks = []
    for key, text in used_fonts.items():
        if not text:
            continue
        family, weight, path, style = FONT_FILES[key]
        if not path.exists():
            continue
        uri = run_pyftsubset_woff(path, text)
        blocks.append(
            f"@font-face {{\n"
            f"  font-family: '{family}';\n"
            f"  font-style: {style};\n"
            f"  font-weight: {weight};\n"
            f"  src: url('{uri}') format('woff');\n"
            f"}}"
        )
    return "\n".join(blocks)


def base_css(font_css: str) -> str:
    """Common CSS animations, reduced-motion shutdown, and typography rules."""
    if STATIC_MODE:
        return (
            f"{font_css}\n"
            ".anim-enter { opacity: 1; transform: none; }\n"
            ".anim-bar { opacity: 1; }\n"
            ".anim-motion { display: none; }\n"
            ".reduced-motion-fallback { display: inline; }\n"
        )

    return f"""{font_css}
@keyframes cardFadeUp {{
  0% {{ opacity: 0; transform: translateY(14px); }}
  100% {{ opacity: 1; transform: translateY(0); }}
}}
@keyframes fadeInOnly {{
  0% {{ opacity: 0; }}
  100% {{ opacity: 1; }}
}}
@keyframes starTwinkle {{
  0%, 100% {{ opacity: 0.25; }}
  50% {{ opacity: 0.95; }}
}}
@keyframes livePulse {{
  0%, 100% {{ opacity: 1; }}
  50% {{ opacity: 0.35; }}
}}
.anim-enter {{
  opacity: 0;
  animation: cardFadeUp 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}}
.anim-fade {{
  opacity: 0;
  animation: fadeInOnly 0.55s ease-out forwards;
}}
.twinkle-a {{ animation: starTwinkle 3.4s ease-in-out infinite; }}
.twinkle-b {{ animation: starTwinkle 4.8s ease-in-out 1.2s infinite; }}
.live-dot {{ animation: livePulse 2s ease-in-out infinite; }}
.reduced-motion-fallback {{ display: none; }}
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    animation: none !important;
    transition: none !important;
  }}
  .anim-enter, .anim-fade {{
    opacity: 1 !important;
    transform: none !important;
  }}
  .anim-motion {{ display: none !important; }}
  .reduced-motion-fallback {{ display: inline !important; }}
}}"""


def anim_attrs(delay_s: float, kind: str = "enter") -> str:
    if STATIC_MODE:
        return 'class="anim-enter"'
    cls = "anim-enter" if kind == "enter" else "anim-fade"
    return f'class="{cls}" style="animation-delay: {delay_s:.2f}s;"'


def load_portrait_data_uri() -> str:
    if not PORTRAIT_PATH.exists():
        return ""
    b64 = base64.b64encode(PORTRAIT_PATH.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def format_short_date(date_str: str) -> str:
    if not date_str:
        return "N/A"
    d = dt.date.fromisoformat(date_str)
    return d.strftime("%b %d, %Y").replace(" 0", " ")


def render_hero(data: dict) -> str:
    kicker = "ARPIT MAHAJAN  •  AI & ML ENGINEER"
    name = "Arpit Mahajan"
    tagline = "Building applied AI systems—from LLMs and RAG pipelines to production web apps."
    bio = "B.Tech CSE (AI & ML)  •  Python, FastAPI, LangChain, Next.js, React & Computer Vision"
    pill1 = "Open to SWE & AI/ML Roles"
    pill2 = f"{data.get('total_contributions', 0)} Contributions (1Y)"
    pill3 = "Pathankot, Punjab"

    font_css = build_font_face_css(
        {
            "outfit_extrabold": name,
            "jakarta_semibold": kicker + pill1 + pill2 + pill3,
            "jakarta_regular": bio,
            "cormorant_italic": tagline,
        }
    )
    css = base_css(font_css)
    portrait_uri = load_portrait_data_uri()

    orbit_anim = ""
    if not STATIC_MODE:
        orbit_anim = (
            '<animateTransform attributeName="transform" type="rotate" '
            'from="0 748 130" to="360 748 130" dur="38s" repeatCount="indefinite"/>'
        )
    sat_anim = ""
    if not STATIC_MODE:
        sat_anim = (
            '<animateTransform attributeName="transform" type="rotate" '
            'from="0 748 130" to="360 748 130" dur="18s" repeatCount="indefinite"/>'
        )

    portrait_block = ""
    if portrait_uri:
        portrait_block = f"""
      <g clip-path="url(#portraitClip)">
        <circle cx="748" cy="130" r="88" fill="#0b1326"/>
        <image href="{portrait_uri}" x="658" y="42" width="180" height="180" preserveAspectRatio="xMidYMin slice"/>
      </g>"""

    kicker_w = estimate_text_px(kicker, 10.5) + 46
    p1_w = estimate_text_px(pill1, 11.5) + 26
    p2_w = estimate_text_px(pill2, 11.5) + 26
    p3_w = estimate_text_px(pill3, 11.5) + 26
    p2_x = 40 + p1_w + 10
    p3_x = p2_x + p2_w + 10

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 260" width="900" height="260" fill="none">
  <defs>
    <linearGradient id="heroBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="55%" stop-color="#0d1322"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <radialGradient id="cyanGlow" cx="78%" cy="46%" r="38%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.22"/>
      <stop offset="60%" stop-color="#a855f7" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#09090b" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="leftGlow" cx="15%" cy="20%" r="45%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#09090b" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="nameGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="60%" stop-color="#e0f2fe"/>
      <stop offset="100%" stop-color="#a5f3fc"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect width="900" height="260" rx="18"/>
    </clipPath>
    <clipPath id="portraitClip">
      <circle cx="748" cy="130" r="88"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#cardClip)">
    <rect width="900" height="260" fill="url(#heroBg)"/>
    <rect width="900" height="260" fill="url(#cyanGlow)"/>
    <rect width="900" height="260" fill="url(#leftGlow)"/>

    <!-- Subtle starfield matching portfolio -->
    <circle cx="72" cy="36" r="1.3" fill="#e0f2fe" class="twinkle-a"/>
    <circle cx="215" cy="24" r="1.0" fill="#22d3ee" class="twinkle-b"/>
    <circle cx="430" cy="42" r="1.4" fill="#ffffff" class="twinkle-a"/>
    <circle cx="560" cy="28" r="1.1" fill="#e9d5ff" class="twinkle-b"/>
    <circle cx="620" cy="215" r="1.3" fill="#22d3ee" class="twinkle-a"/>
    <circle cx="845" cy="44" r="1.5" fill="#bae6fd" class="twinkle-b"/>
    <circle cx="868" cy="210" r="1.2" fill="#e0f2fe" class="twinkle-a"/>

    <!-- Orbital rings & portrait -->
    <g {anim_attrs(0.10)}>
      <circle cx="748" cy="130" r="118" stroke="#ffffff" stroke-opacity="0.06" stroke-width="1"/>
      <g class="anim-motion">
        <circle cx="748" cy="130" r="102" stroke="#22d3ee" stroke-opacity="0.34" stroke-width="1.2" stroke-dasharray="6 8">
          {orbit_anim}
        </circle>
        <g>
          {sat_anim}
          <circle cx="850" cy="130" r="4" fill="#22d3ee"/>
        </g>
      </g>
      <g class="reduced-motion-fallback">
        <circle cx="748" cy="130" r="102" stroke="#22d3ee" stroke-opacity="0.34" stroke-width="1.2" stroke-dasharray="6 8"/>
        <circle cx="850" cy="130" r="4" fill="#22d3ee"/>
      </g>
      {portrait_block}
      <circle cx="748" cy="130" r="88.5" stroke="#22d3ee" stroke-opacity="0.5" stroke-width="1.5"/>
    </g>

    <!-- Kicker pill -->
    <g {anim_attrs(0.05)}>
      <rect x="40" y="34" width="{kicker_w:.0f}" height="26" rx="13" fill="#0f172a" stroke="#22d3ee" stroke-opacity="0.38" stroke-width="1"/>
      <circle cx="56" cy="47" r="4" fill="#10b981" class="live-dot"/>
      <text x="68" y="51" fill="#e0f2fe" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.4">{esc(kicker)}</text>
    </g>

    <!-- Name -->
    <g {anim_attrs(0.14)}>
      <text x="40" y="116" fill="url(#nameGrad)" font-family="'Outfit', sans-serif" font-size="48" font-weight="800" letter-spacing="-0.6">{esc(name)}</text>
    </g>

    <!-- One line editorial tagline -->
    <g {anim_attrs(0.24)}>
      <text x="40" y="150" fill="#e0f2fe" font-family="'Cormorant Garamond', Georgia, serif" font-size="19.5" font-style="italic" font-weight="500">{esc(tagline)}</text>
    </g>

    <!-- Technical focus line -->
    <g {anim_attrs(0.32)}>
      <text x="40" y="182" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="13" font-weight="400">{esc(bio)}</text>
    </g>

    <!-- Bottom pills -->
    <g {anim_attrs(0.38)}>
      <rect x="40" y="204" width="{p1_w:.0f}" height="26" rx="8" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.10"/>
      <text x="{40 + p1_w / 2:.1f}" y="221" text-anchor="middle" fill="#cbd5e1" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="600">{esc(pill1)}</text>

      <rect x="{p2_x:.0f}" y="204" width="{p2_w:.0f}" height="26" rx="8" fill="#083344" stroke="#22d3ee" stroke-opacity="0.35"/>
      <text x="{p2_x + p2_w / 2:.1f}" y="221" text-anchor="middle" fill="#a5f3fc" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="600">{esc(pill2)}</text>

      <rect x="{p3_x:.0f}" y="204" width="{p3_w:.0f}" height="26" rx="8" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.10"/>
      <text x="{p3_x + p3_w / 2:.1f}" y="221" text-anchor="middle" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11.5" font-weight="600">{esc(pill3)}</text>
    </g>

    <rect x="0.75" y="0.75" width="898.5" height="258.5" rx="17.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_tile(
    filename: str,
    eyebrow: str,
    title: str,
    subtitle: str,
    accent: str,
    icon_paths: str,
    delay_s: float,
) -> str:
    font_css = build_font_face_css(
        {
            "outfit_bold": title,
            "jakarta_semibold": eyebrow + subtitle,
            "jakarta_regular": subtitle,
        }
    )
    css = base_css(font_css)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 296 120" width="296" height="120" fill="none">
  <defs>
    <linearGradient id="tileBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1322"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <radialGradient id="tileGlow" cx="88%" cy="15%" r="65%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#0d1322" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="tileClip">
      <rect width="296" height="120" rx="14"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#tileClip)">
    <g {anim_attrs(delay_s)}>
      <rect width="296" height="120" rx="14" fill="url(#tileBg)"/>
      <rect width="296" height="120" rx="14" fill="url(#tileGlow)"/>
      <rect x="20" y="0" width="256" height="2" rx="1" fill="{accent}" fill-opacity="0.75"/>

      <!-- Icon chip -->
      <rect x="242" y="18" width="34" height="34" rx="9" fill="#09090b" stroke="{accent}" stroke-opacity="0.40" stroke-width="1"/>
      <g transform="translate(250, 26)" stroke="{accent}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" fill="none">
        {icon_paths}
      </g>

      <text x="20" y="34" fill="{accent}" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.4">{esc(eyebrow)}</text>
      <text x="20" y="67" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="21" font-weight="700">{esc(title)}</text>
      <text x="20" y="96" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(subtitle)}</text>
    </g>
    <rect x="0.75" y="0.75" width="294.5" height="118.5" rx="13.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_monthly_chart(data: dict) -> str:
    eyebrow = "GITHUB TELEMETRY"
    heading = "Monthly Contributions & Streaks"
    period_label = "Last 12 Months"

    total = data.get("total_contributions", 0)
    cur_streak = data.get("current_streak", 0)
    long_streak = data.get("longest_streak", 0)
    active_days = data.get("active_days", 0)
    total_days = max(data.get("total_days", 365), 1)
    active_pct = (active_days / total_days) * 100.0
    busiest = data.get("busiest_day", {"date": "", "count": 0})
    busiest_count = busiest.get("count", 0)
    busiest_date = format_short_date(busiest.get("date", ""))

    monthly = data.get("monthly", [])[-12:]
    max_month = max((m["count"] for m in monthly), default=1)
    max_month = max(max_month, 1)

    kpis = [
        ("TOTAL (1 YEAR)", f"{total:,}", f"{active_days} active days total", "#22d3ee"),
        ("STREAK", f"{cur_streak}d", f"Longest streak: {long_streak}d", "#34d399"),
        ("ACTIVE DAYS", f"{active_days}", f"{active_pct:.1f}% of {total_days} days", "#c084fc"),
        ("BUSIEST DAY", f"{busiest_count}", busiest_date, "#fbbf24"),
    ]

    all_bold_text = heading + "".join(k[1] for k in kpis)
    all_semi_text = eyebrow + period_label + "".join(k[0] + str(m["count"]) + m["label"] for k, m in zip(kpis, monthly)) + "".join(str(m["count"]) + m["label"] for m in monthly)
    all_reg_text = "".join(k[2] for k in kpis) + "0" + str(max_month // 2) + str(max_month)

    font_css = build_font_face_css(
        {
            "outfit_bold": all_bold_text,
            "jakarta_semibold": all_semi_text,
            "jakarta_regular": all_reg_text,
        }
    )
    css = base_css(font_css)

    kpi_svg = []
    for idx, (label, val, sub, color) in enumerate(kpis):
        kx = 34 + idx * 211
        kpi_svg.append(
            f"""
    <g {anim_attrs(0.95 + idx * 0.08)}>
      <rect x="{kx}" y="68" width="199" height="66" rx="11" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.08"/>
      <rect x="{kx + 14}" y="68" width="48" height="2" rx="1" fill="{color}"/>
      <text x="{kx + 14}" y="88" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5" font-weight="600" letter-spacing="1.2">{esc(label)}</text>
      <text x="{kx + 14}" y="114" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="22" font-weight="700">{esc(val)}</text>
      <text x="{kx + 185}" y="124" text-anchor="end" fill="{color}" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="400">{esc(sub)}</text>
    </g>"""
        )

    # Bar chart geometry: y=162 (top) .. y=296 (baseline), max height = 130
    chart_bottom = 296
    chart_max_h = 122
    slot_w = 68.0
    bar_w = 34.0
    start_x = 58.0

    grid_svg = []
    for frac in (0.0, 0.5, 1.0):
        gy = chart_bottom - chart_max_h * frac
        gval = int(round(max_month * frac))
        grid_svg.append(
            f'<line x1="52" y1="{gy:.1f}" x2="866" y2="{gy:.1f}" stroke="#ffffff" stroke-opacity="0.06" stroke-dasharray="3 4"/>'
        )
        grid_svg.append(
            f'''<text x="44" y="{gy + 3.5:.1f}" text-anchor="end" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10">{gval}</text>'''
        )

    bars_anim_svg = []
    bars_static_svg = []
    for idx, m in enumerate(monthly):
        cnt = m["count"]
        bx = start_x + idx * slot_w + (slot_w - bar_w) / 2
        bh = max(4.0, (cnt / max_month) * chart_max_h) if cnt > 0 else 2.0
        by = chart_bottom - bh
        is_peak = cnt == max_month and cnt > 0
        fill_id = "barPeakGrad" if is_peak else "barGrad"
        label_color = "#22d3ee" if is_peak else "#94a3b8"
        val_color = "#e0f2fe" if is_peak else "#cbd5e1"
        delay = 1.15 + idx * 0.045

        bars_static_svg.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="6" fill="url(#{fill_id})"/>'
        )

        if STATIC_MODE:
            bars_anim_svg.append(
                f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="6" fill="url(#{fill_id})"/>'
            )
        else:
            bars_anim_svg.append(
                f"""<rect x="{bx:.1f}" y="{chart_bottom:.1f}" width="{bar_w:.1f}" height="0" rx="6" fill="url(#{fill_id})">
          <animate attributeName="y" from="{chart_bottom:.1f}" to="{by:.1f}" dur="0.55s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
          <animate attributeName="height" from="0" to="{bh:.1f}" dur="0.55s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines="0.22 1 0.36 1"/>
        </rect>"""
            )

        bars_static_svg.append(
            f'''<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="{val_color}" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{cnt}</text>'''
        )
        bars_anim_svg.append(
            f'''<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" fill="{val_color}" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" {anim_attrs(delay + 0.18, "fade")}>{cnt}</text>'''
        )
        month_lbl = f'''<text x="{bx + bar_w / 2:.1f}" y="317" text-anchor="middle" fill="{label_color}" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="600">{esc(m["label"])}</text>'''
        bars_static_svg.append(month_lbl)
        bars_anim_svg.append(month_lbl)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 340" width="900" height="340" fill="none">
  <defs>
    <linearGradient id="chartBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="100%" stop-color="#0d1322"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.88"/>
      <stop offset="100%" stop-color="#0891b2" stop-opacity="0.35"/>
    </linearGradient>
    <linearGradient id="barPeakGrad" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#67e8f9"/>
      <stop offset="100%" stop-color="#06b6d4" stop-opacity="0.65"/>
    </linearGradient>
    <clipPath id="chartClip">
      <rect width="900" height="340" rx="16"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#chartClip)">
    <rect width="900" height="340" fill="url(#chartBg)"/>
    <g {anim_attrs(0.88)}>
      <text x="34" y="31" fill="#22d3ee" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.5">{esc(eyebrow)}</text>
      <text x="34" y="54" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="22" font-weight="700">{esc(heading)}</text>
      <text x="866" y="52" text-anchor="end" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(period_label)}</text>
    </g>

    {''.join(kpi_svg)}

    <g {anim_attrs(1.05)}>
      {''.join(grid_svg)}
    </g>

    <g class="anim-motion">
      {''.join(bars_anim_svg)}
    </g>
    <g class="reduced-motion-fallback">
      {''.join(bars_static_svg)}
    </g>

    <rect x="0.75" y="0.75" width="898.5" height="338.5" rx="15.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_experience() -> str:
    eyebrow = "JOURNEY & LEADERSHIP"
    heading = "Experience"
    subtitle = "Internships & Student Leadership"

    all_bold = heading + "".join(item["role"] for item in EXPERIENCE_ITEMS)
    all_semi = eyebrow + subtitle + "".join(
        item["dates"] + item["location"] + "".join(item["skills"]) for item in EXPERIENCE_ITEMS
    )
    all_reg = "".join(item["org"] for item in EXPERIENCE_ITEMS)

    font_css = build_font_face_css(
        {
            "outfit_bold": all_bold,
            "jakarta_semibold": all_semi,
            "jakarta_regular": all_reg,
        }
    )
    css = base_css(font_css)

    rows_svg = []
    for idx, item in enumerate(EXPERIENCE_ITEMS):
        ry = 68 + idx * 64
        delay = 1.58 + idx * 0.09
        accent = item["accent"]
        date_w = estimate_text_px(item["dates"], 10.5) + (28 if item["is_live"] else 18)
        date_x = 866 - date_w
        dot_svg = (
            f'<circle cx="{date_x + 12:.1f}" cy="{ry + 17}" r="3.2" fill="#10b981" class="live-dot"/>'
            if item["is_live"]
            else ""
        )
        date_tx = date_x + (21 if item["is_live"] else 10)

        # Skill pills inline on right-bottom or after org? Place compact pills on bottom right!
        pill_group = []
        px = 866.0
        for skill in reversed(item["skills"]):
            pw = estimate_text_px(skill, 9.8) + 16
            px -= pw
            pill_group.append(
                f'<rect x="{px:.1f}" y="{ry + 31}" width="{pw:.1f}" height="18" rx="5" fill="#09090b" stroke="#ffffff" stroke-opacity="0.10"/>'
                f'''<text x="{px + pw / 2:.1f}" y="{ry + 43}" text-anchor="middle" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.8" font-weight="600">{esc(skill)}</text>'''
            )
            px -= 6

        loc_text = item["location"]
        rows_svg.append(
            f"""
    <g {anim_attrs(delay)}>
      <!-- Timeline node -->
      <circle cx="44" cy="{ry + 27}" r="7" fill="#09090b" stroke="{accent}" stroke-width="2"/>
      <circle cx="44" cy="{ry + 27}" r="2.8" fill="{accent}"/>

      <!-- Row card -->
      <rect x="64" y="{ry}" width="804" height="54" rx="11" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.08"/>
      <rect x="64" y="{ry + 10}" width="3" height="34" rx="1.5" fill="{accent}"/>

      <text x="80" y="{ry + 22}" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="16" font-weight="700">{esc(item["role"])}</text>
      <text x="80" y="{ry + 42}" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="400">{esc(item["org"])}</text>

      <!-- Date badge -->
      <rect x="{date_x:.1f}" y="{ry + 6}" width="{date_w:.1f}" height="21" rx="10.5" fill="#09090b" stroke="#ffffff" stroke-opacity="0.12"/>
      {dot_svg}
      <text x="{date_tx:.1f}" y="{ry + 20}" fill="#e2e8f0" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{esc(item["dates"])}</text>

      <!-- Skill pills & location -->
      {''.join(pill_group)}
      <text x="{px - 4:.1f}" y="{ry + 43}" text-anchor="end" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{esc(loc_text)}</text>
    </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 332" width="900" height="332" fill="none">
  <defs>
    <linearGradient id="expBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="100%" stop-color="#0d1322"/>
    </linearGradient>
    <clipPath id="expClip">
      <rect width="900" height="332" rx="16"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#expClip)">
    <rect width="900" height="332" fill="url(#expBg)"/>

    <g {anim_attrs(1.52)}>
      <text x="34" y="29" fill="#22d3ee" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.5">{esc(eyebrow)}</text>
      <text x="34" y="51" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="21" font-weight="700">{esc(heading)}</text>
      <text x="868" y="49" text-anchor="end" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(subtitle)}</text>
      <line x1="44" y1="84" x2="44" y2="296" stroke="#22d3ee" stroke-opacity="0.22" stroke-width="1.8" stroke-dasharray="3 4"/>
    </g>

    {''.join(rows_svg)}

    <rect x="0.75" y="0.75" width="898.5" height="330.5" rx="15.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_achievements() -> str:
    eyebrow = "HONORS & MILESTONES"
    heading = "Achievements & Recognition"
    subtitle = "13 Honors  •  30 Verified Certifications  ↗"
    footer_left = "IIT Madras & IIT KGP NPTEL Honours  •  Microsoft  •  IBM  •  nasscom"
    footer_right = "View All Milestones ↗"

    all_bold = heading + "".join(a["title"] for a in ACHIEVEMENT_ITEMS)
    all_semi = eyebrow + subtitle + footer_right + "".join(a["rank"] for a in ACHIEVEMENT_ITEMS)
    all_reg = footer_left + "".join(a["org"] for a in ACHIEVEMENT_ITEMS)

    font_css = build_font_face_css(
        {
            "outfit_bold": all_bold,
            "jakarta_semibold": all_semi,
            "jakarta_regular": all_reg,
        }
    )
    css = base_css(font_css)

    cards_svg = []
    for idx, item in enumerate(ACHIEVEMENT_ITEMS):
        col = idx % 2
        row = idx // 2
        ax = 34 + col * 422
        ay = 68 + row * 74
        delay = 3.05 + idx * 0.06
        accent = item["accent"]
        pill_w = estimate_text_px(item["rank"], 9.5) + 20

        cards_svg.append(
            f"""
    <g {anim_attrs(delay)}>
      <rect x="{ax}" y="{ay}" width="410" height="64" rx="11" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.08"/>
      <rect x="{ax}" y="{ay + 12}" width="3" height="40" rx="1.5" fill="{accent}"/>

      <rect x="{ax + 14}" y="{ay + 9}" width="{pill_w:.1f}" height="18" rx="5" fill="{item["pill_bg"]}" stroke="{accent}" stroke-opacity="0.35"/>
      <text x="{ax + 14 + pill_w / 2:.1f}" y="{ay + 21}" text-anchor="middle" fill="{item["pill_text"]}" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5" font-weight="600" letter-spacing="0.8">{esc(item["rank"])}</text>

      <text x="{ax + 14}" y="{ay + 41}" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="15" font-weight="700">{esc(item["title"])}</text>
      <text x="{ax + 14}" y="{ay + 56}" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="400">{esc(item["org"])}</text>
    </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 340" width="900" height="340" fill="none">
  <defs>
    <linearGradient id="achBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="100%" stop-color="#0d1322"/>
    </linearGradient>
    <radialGradient id="achGoldGlow" cx="18%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#fbbf24" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#09090b" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="achClip">
      <rect width="900" height="340" rx="16"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#achClip)">
    <rect width="900" height="340" fill="url(#achBg)"/>
    <rect width="900" height="340" fill="url(#achGoldGlow)"/>

    <g {anim_attrs(3.00)}>
      <text x="34" y="29" fill="#fbbf24" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.5">{esc(eyebrow)}</text>
      <text x="34" y="51" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="21" font-weight="700">{esc(heading)}</text>
      <text x="866" y="49" text-anchor="end" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(subtitle)}</text>
    </g>

    {''.join(cards_svg)}

    <g {anim_attrs(3.42)}>
      <rect x="34" y="292" width="832" height="30" rx="8" fill="#09090b" stroke="#ffffff" stroke-opacity="0.08"/>
      <text x="48" y="311" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="400">{esc(footer_left)}</text>
      <text x="852" y="311" text-anchor="end" fill="#22d3ee" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="600">{esc(footer_right)}</text>
    </g>

    <rect x="0.75" y="0.75" width="898.5" height="338.5" rx="15.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_skills() -> str:
    eyebrow = "TECHNICAL ARSENAL"
    heading = "Technical Skills"
    subtitle = "Full-Stack  •  AI / ML  •  Cloud & Core CS"

    all_bold = heading
    all_semi = eyebrow + subtitle + "".join(
        grp["category"] + "".join(grp["items"]) for grp in SKILL_GROUPS
    )

    font_css = build_font_face_css(
        {
            "outfit_bold": all_bold,
            "jakarta_semibold": all_semi,
        }
    )
    css = base_css(font_css)

    groups_svg = []
    for idx, grp in enumerate(SKILL_GROUPS):
        gy = 68 + idx * 66
        delay = 3.50 + idx * 0.07
        accent = grp["accent"]

        pills_svg = []
        px = 48.0
        for item in grp["items"]:
            pw = max(36.0, estimate_text_px(item, 10.5) + 18)
            pills_svg.append(
                f'<rect x="{px:.1f}" y="{gy + 26}" width="{pw:.1f}" height="22" rx="6" fill="{grp["pill_bg"]}" stroke="{accent}" stroke-opacity="0.30" stroke-width="0.9"/>'
                f'''<text x="{px + pw / 2:.1f}" y="{gy + 41}" text-anchor="middle" fill="{grp["pill_text"]}" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{esc(item)}</text>'''
            )
            px += pw + 7

        groups_svg.append(
            f"""
    <g {anim_attrs(delay)}>
      <rect x="34" y="{gy}" width="832" height="56" rx="11" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.08"/>
      <rect x="34" y="{gy + 10}" width="3" height="36" rx="1.5" fill="{accent}"/>
      <text x="48" y="{gy + 18}" fill="{accent}" font-family="'Plus Jakarta Sans', sans-serif" font-size="9.5" font-weight="600" letter-spacing="1.2">{esc(grp["category"])}</text>
      {''.join(pills_svg)}
    </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 412" width="900" height="412" fill="none">
  <defs>
    <linearGradient id="skillsBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="100%" stop-color="#0d1322"/>
    </linearGradient>
    <radialGradient id="skillsGlow" cx="85%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#22d3ee" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#09090b" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="skillsClip">
      <rect width="900" height="412" rx="16"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#skillsClip)">
    <rect width="900" height="412" fill="url(#skillsBg)"/>
    <rect width="900" height="412" fill="url(#skillsGlow)"/>

    <g {anim_attrs(3.45)}>
      <text x="34" y="29" fill="#22d3ee" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.5">{esc(eyebrow)}</text>
      <text x="34" y="51" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="21" font-weight="700">{esc(heading)}</text>
      <text x="866" y="49" text-anchor="end" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(subtitle)}</text>
    </g>

    {''.join(groups_svg)}

    <rect x="0.75" y="0.75" width="898.5" height="410.5" rx="15.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_repo_card(card: dict, repo_meta: dict, delay_s: float) -> str:
    title = card["title"]
    status = card["status"]
    desc = card["desc"]
    accent = card["accent"]
    pill_bg = card["pill_bg"]
    pill_text = card["pill_text"]
    tags = card["tags"]

    cta = "View Project ↗"
    if repo_meta:
        stars = int(repo_meta.get("stars", 0))
        forks = int(repo_meta.get("forks", 0))
        lang = repo_meta.get("language") or tags[0]
        star_lbl = "star" if stars == 1 else "stars"
        fork_lbl = "fork" if forks == 1 else "forks"
        stats_text = f"{stars} {star_lbl}  •  {forks} {fork_lbl}  •  {lang}"
    else:
        stats_text = card.get("meta_fallback", "Featured Project")

    font_css = build_font_face_css(
        {
            "outfit_bold": title,
            "jakarta_semibold": status + "".join(tags) + cta + stats_text,
            "jakarta_regular": desc,
        }
    )
    css = base_css(font_css)

    dot_svg = ""
    text_offset = 12
    if card["is_live"]:
        dot_svg = '<circle cx="13" cy="12" r="3.5" fill="#10b981" class="live-dot"/>'
        text_offset = 22

    status_width = estimate_text_px(status, 11) + text_offset + 14
    badge_x = 34 + estimate_text_px(title, 21) + 16

    # Render stack pills sequentially
    pills_svg = []
    px = 34.0
    for tag in tags:
        pw = max(62.0, estimate_text_px(tag, 11) + 22)
        pills_svg.append(
            f'<rect x="{px:.0f}" y="86" width="{pw:.0f}" height="24" rx="7" fill="{pill_bg}" stroke="{accent}" stroke-opacity="0.32" stroke-width="1"/>'
            f'''<text x="{px + pw / 2:.1f}" y="102" text-anchor="middle" fill="{pill_text}" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="600">{esc(tag)}</text>'''
        )
        px += pw + 8

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 126" width="900" height="126" fill="none">
  <defs>
    <linearGradient id="repoBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0d1322"/>
      <stop offset="100%" stop-color="#0f172a"/>
    </linearGradient>
    <radialGradient id="repoGlow" cx="12%" cy="20%" r="48%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#0d1322" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="repoClip">
      <rect width="900" height="126" rx="14"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#repoClip)">
    <g {anim_attrs(delay_s)}>
      <rect width="900" height="126" fill="url(#repoBg)"/>
      <rect width="900" height="126" fill="url(#repoGlow)"/>
      <rect x="0" y="16" width="4" height="94" rx="2" fill="{accent}"/>

      <!-- Title -->
      <text x="34" y="40" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="21" font-weight="700">{esc(title)}</text>

      <!-- Live/Repo status pill -->
      <g transform="translate({badge_x:.1f}, 21)">
        <rect width="{status_width:.0f}" height="24" rx="12" fill="#0f172a" stroke="#ffffff" stroke-opacity="0.14"/>
        {dot_svg}
        <text x="{text_offset}" y="16" fill="#e2e8f0" font-family="'Plus Jakarta Sans', sans-serif" font-size="11" font-weight="600">{esc(status)}</text>
      </g>

      <!-- Right-aligned stats -->
      <text x="868" y="38" text-anchor="end" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(stats_text)}</text>

      <!-- Description -->
      <text x="34" y="68" fill="#cbd5e1" font-family="'Plus Jakarta Sans', sans-serif" font-size="13.5" font-weight="400">{esc(desc)}</text>

      <!-- Stack tags -->
      {''.join(pills_svg)}

      <!-- Right-aligned CTA -->
      <text x="868" y="102" text-anchor="end" fill="{accent}" font-family="'Plus Jakarta Sans', sans-serif" font-size="12.5" font-weight="600">{esc(cta)}</text>
    </g>
    <rect x="0.75" y="0.75" width="898.5" height="124.5" rx="13.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def render_contribution_graph(data: dict) -> str:
    eyebrow = "BRAND HEATMAP"
    title = "Contribution Activity"
    total = data.get("total_contributions", 0)
    subtitle = f"{total:,} contributions in the last year"
    legend_less = "Less"
    legend_more = "More"
    updated = f"Refreshed daily • {data.get('generated_at', '')[:10]}"
    day_labels = [(1, "Mon"), (3, "Wed"), (5, "Fri")]

    weeks = data.get("weeks", [])[-53:]
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

    font_css = build_font_face_css(
        {
            "outfit_bold": title,
            "jakarta_semibold": eyebrow + subtitle + legend_less + legend_more + "".join(month_names) + "MonWedFri",
            "jakarta_regular": updated,
        }
    )
    css = base_css(font_css)

    # Cyan brand contribution scale matching portfolio theme
    level_colors = {
        0: "#131b2e",
        1: "#0c4a6e",
        2: "#0891b2",
        3: "#06b6d4",
        4: "#22d3ee",
    }

    grid_x0 = 70.0
    grid_y0 = 78.0
    cell = 11.4
    step = 15.0

    # Month markers along top of grid
    month_labels_svg = []
    last_month = None
    for w_idx, week in enumerate(weeks):
        if not week:
            continue
        first_day = dt.date.fromisoformat(week[0]["date"])
        ym = (first_day.year, first_day.month)
        if ym != last_month:
            # Skip label if very close to left edge and would overlap next month
            if w_idx == 0 and first_day.day > 15:
                last_month = ym
                continue
            mx = grid_x0 + w_idx * step
            month_labels_svg.append(
                f'''<text x="{mx:.1f}" y="68" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{first_day.strftime("%b")}</text>'''
            )
            last_month = ym

    day_labels_svg = []
    for row_idx, label in day_labels:
        dy = grid_y0 + row_idx * step + 9.2
        day_labels_svg.append(
            f'''<text x="58" y="{dy:.1f}" text-anchor="end" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10" font-weight="600">{label}</text>'''
        )

    anim_cells = []
    static_cells = []
    for w_idx, week in enumerate(weeks):
        delay = 4.00 + w_idx * 0.015
        for d_idx, day in enumerate(week):
            cx = grid_x0 + w_idx * step
            cy = grid_y0 + d_idx * step
            lvl = int(day.get("level", 0))
            fill = level_colors.get(lvl, "#131b2e")
            stroke_attr = ' stroke="#1e293b" stroke-width="0.6"' if lvl == 0 else ""

            static_cells.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.6" fill="{fill}"{stroke_attr}/>'
            )

            if STATIC_MODE:
                anim_cells.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.6" fill="{fill}"{stroke_attr}/>'
                )
            else:
                pulse = ""
                if lvl == 4:
                    pulse = (
                        f'<animate attributeName="fill-opacity" values="1;0.65;1" '
                        f'dur="2.8s" begin="{delay + 0.5:.2f}s" repeatCount="indefinite"/>'
                    )
                anim_cells.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2.6" fill="{fill}"{stroke_attr} '
                    f'class="anim-fade" style="animation-delay: {delay:.2f}s;">{pulse}</rect>'
                )

    # Bottom legend
    legend_svg = [
        f'''<text x="70" y="202" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{legend_less}</text>'''
    ]
    for i in range(5):
        lx = 102 + i * 16
        legend_svg.append(
            f'<rect x="{lx}" y="192" width="11.4" height="11.4" rx="2.6" fill="{level_colors[i]}"/>'
        )
    legend_svg.append(
        f'''<text x="188" y="202" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600">{legend_more}</text>'''
    )
    legend_svg.append(
        f'''<text x="865" y="202" text-anchor="end" fill="#64748b" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="400">{esc(updated)}</text>'''
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 222" width="900" height="222" fill="none">
  <defs>
    <linearGradient id="graphBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="100%" stop-color="#0d1322"/>
    </linearGradient>
    <clipPath id="graphClip">
      <rect width="900" height="222" rx="16"/>
    </clipPath>
  </defs>
  <style>
{css}
  </style>
  <g clip-path="url(#graphClip)">
    <rect width="900" height="222" fill="url(#graphBg)"/>

    <g {anim_attrs(3.92)}>
      <text x="34" y="29" fill="#22d3ee" font-family="'Plus Jakarta Sans', sans-serif" font-size="10.5" font-weight="600" letter-spacing="1.5">{esc(eyebrow)}</text>
      <text x="34" y="51" fill="#f8fafc" font-family="'Outfit', sans-serif" font-size="21" font-weight="700">{esc(title)}</text>
      <text x="865" y="49" text-anchor="end" fill="#94a3b8" font-family="'Plus Jakarta Sans', sans-serif" font-size="12" font-weight="600">{esc(subtitle)}</text>
      {''.join(month_labels_svg)}
      {''.join(day_labels_svg)}
      {''.join(legend_svg)}
    </g>

    <g class="anim-motion">
      {''.join(anim_cells)}
    </g>
    <g class="reduced-motion-fallback">
      {''.join(static_cells)}
    </g>

    <rect x="0.75" y="0.75" width="898.5" height="220.5" rx="15.5" stroke="#ffffff" stroke-opacity="0.10" stroke-width="1.2"/>
  </g>
</svg>
"""


def main() -> None:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Missing contribution data JSON: {DATA_PATH}")

    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    CARDS_DIR.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, str] = {}
    outputs["hero.svg"] = render_hero(data)

    # Three linked tiles in a row (width="32.5%" each in README)
    outputs["tile-portfolio.svg"] = render_tile(
        filename="tile-portfolio.svg",
        eyebrow="PORTFOLIO",
        title="12+ Applied Builds",
        subtitle="arpit-mhjn1.github.io  ↗",
        accent=PALETTE["cyan"],
        icon_paths='<circle cx="9" cy="9" r="7"/><path d="M2 9h14M9 2a10 10 0 0 1 0 14M9 2a10 10 0 0 0 0 14"/>',
        delay_s=0.45,
    )
    outputs["tile-linkedin.svg"] = render_tile(
        filename="tile-linkedin.svg",
        eyebrow="LINKEDIN",
        title="Let's Connect",
        subtitle="in/arpitmahajan10  ↗",
        accent=PALETTE["sky"],
        icon_paths='<path d="M12 6a4 4 0 0 1 4 4v5h-3v-5a1 1 0 0 0-2 0v5H8v-5a4 4 0 0 1 4-4z"/><rect x="2" y="6" width="3" height="9"/><circle cx="3.5" cy="2.5" r="1.5"/>',
        delay_s=0.60,
    )
    outputs["tile-resume.svg"] = render_tile(
        filename="tile-resume.svg",
        eyebrow="RESUME & EMAIL",
        title="View Resume",
        subtitle="mahajanarpit37@gmail.com  ↗",
        accent=PALETTE["violet"],
        icon_paths='<path d="M10 1H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h8a2 2 0 0 0 2-2V5z"/><path d="M10 1v4h4"/><path d="M5 9h6M5 12h4"/>',
        delay_s=0.75,
    )

    outputs["contributions-monthly.svg"] = render_monthly_chart(data)
    outputs["experience.svg"] = render_experience()

    repos = data.get("repos", {})
    for idx, card in enumerate(FEATURED_CARDS):
        repo_meta = repos.get(card["repo"], {})
        outputs[card["filename"]] = render_repo_card(card, repo_meta, delay_s=1.98 + idx * 0.08)

    outputs["achievements.svg"] = render_achievements()
    outputs["skills.svg"] = render_skills()
    outputs["contribution-graph.svg"] = render_contribution_graph(data)

    for filename, svg_content in outputs.items():
        dest = CARDS_DIR / filename
        dest.write_text(svg_content, encoding="utf-8")
        print(f"Generated {dest.relative_to(ROOT_DIR)} ({len(svg_content):,} bytes) [STATIC={int(STATIC_MODE)}]")


if __name__ == "__main__":
    main()
