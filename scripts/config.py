"""Configuration, design tokens, and curated metadata for @elsonkjimmy's Living Identity profile."""

GITHUB_USERNAME = "elsonkjimmy"
DISPLAY_NAME = "EL SONK JIMMY"
DISPLAY_SUBNAME = "(Jimmy Mafo)"
ROLE_LINE = "Fullstack Developer & Mobile Builder"
LOCATION_LABEL = "On the public internet · Cameroon"
BIO_LINE = (
    "Fullstack Developer & Mobile Builder | React, React Native, Flutter, Python | "
    "AI & Climate Tech Enthusiast | Building products that matter"
)

# Dark obsidian design tokens matching the Living Identity visual system
THEME = {
    "bg_outer": "#040508",
    "bg_card": "#080a10",
    "bg_card_elevated": "#0c0f18",
    "border": "#1b2130",
    "border_glow": "#2a334a",
    "grid_line": "#131722",
    "text_primary": "#eef2f7",
    "text_secondary": "#b6c0d2",
    "text_muted": "#6e788c",
    "accent_coral": "#ff5442",
    "accent_coral_soft": "#ff7a66",
    "accent_cyan": "#00d8d6",
    "accent_amber": "#f5a623",
    "accent_green": "#22c55e",
    "accent_blue": "#3b82f6",
}

# Language color overrides for high contrast on dark obsidian backgrounds
LANG_COLORS = {
    "HTML": "#e85935",
    "TypeScript": "#38bdf8",
    "Blade": "#ff5442",
    "JavaScript": "#facc15",
    "Java": "#f5a623",
    "PHP": "#8b93d6",
    "Dart": "#00d8d6",
    "Python": "#4b9eff",
    "CSS": "#a78bfa",
    "C": "#94a3b8",
    "Kotlin": "#a97bff",
    "Swift": "#ff6b4a",
    "Vue": "#42b883",
}

# Short badges shown inside constellation & timeline nodes
LANG_BADGES = {
    "HTML": "5",
    "TypeScript": "TS",
    "Blade": "BL",
    "JavaScript": "JS",
    "Java": "J",
    "PHP": "PHP",
    "Dart": "DT",
    "Python": "PY",
    "CSS": "CS",
    "C": "C",
    "Kotlin": "KT",
}

# Curated descriptions so cards never show generic placeholder text
CURATED_DESCRIPTIONS = {
    "obsidian-cours": "Interactive course vault and structured study hub published directly from Obsidian.",
    "TP8": "Fullstack Laravel & Blade web application built with structured MVC architecture.",
    "cepojt-nfc-p2p": "Offline-first mobile payment system powered by NFC peer-to-peer transfers.",
    "g4-wifi-manager": "Android utility app for smart Wi-Fi diagnostics and network management.",
    "ESJ-Downloader-PRO": "Fast desktop/web media downloader with a sleek dark user interface.",
    "inventory": "Java inventory and stock tracking system designed for small businesses.",
    "EAB-JIMMY": "Java application suite developed for structured academic & business workflows.",
    "lan-clip": "Lightweight Python LAN clipboard sync tool across local devices.",
    "vendor-tracker": "TypeScript web tracker for managing vendors, stock, and daily activity.",
    "airwatch-cameroun": "AI-powered air quality monitoring across 42 Cameroon cities (IndabaX Winner 2026).",
    "Dress-Up": "Mobile-first fashion technology platform with smart style recommendations.",
    "PruneVision": "Computer vision application for crop quality assessment and AgTech.",
    "evaltrack": "Structured evaluation tracking system for teams and academic cohorts.",
}

# Repositories to exclude when selecting featured public projects
EXCLUDED_REPOS = {GITHUB_USERNAME, "elsonkjimmy"}

# Social and contact links preserved from the existing profile
SOCIAL_LINKS = [
    ("Portfolio", "https://lunava.me/elsonkjimmy/"),
    ("LinkedIn", "https://www.linkedin.com/in/jimmy-d-9638a1329"),
    ("X / Twitter", "https://x.com/jimmy_sonk28624"),
    ("Instagram", "https://www.instagram.com/jimm.ytresor"),
    ("Email", "mailto:elsonkjimmy@gmail.com"),
]

# Highlighted flagship products from the user's real history
FLAGSHIP_HIGHLIGHTS = [
    {
        "name": "AirWatch Cameroun",
        "repo": "airwatch-cameroun",
        "badge": "Hackathon Winner · IndabaX 2026",
        "summary": "AI air quality monitoring covering 42 Cameroon cities with XGBoost & Scikit-learn.",
        "demo": "https://airwatch-cameroun.vercel.app",
    },
    {
        "name": "PruneVision",
        "repo": "PruneVision",
        "badge": "AgTech · Computer Vision",
        "summary": "Agriculture-focused vision application for crop inspection and quality assessment.",
        "demo": "https://prune-vision.vercel.app",
    },
    {
        "name": "Dress-Up",
        "repo": "Dress-Up",
        "badge": "Fashion Tech · Mobile-First",
        "summary": "Interactive style recommendation platform bridging design and engineering.",
        "demo": None,
    },
    {
        "name": "EvalTrack",
        "repo": "evaltrack",
        "badge": "Productivity · Evaluation",
        "summary": "Structured evaluation tracking system for projects and cohorts.",
        "demo": None,
    },
]
