"""Single source of truth for kelick data (bio/works/prices/contact).

Typed tuples keep the old unpacking behaviour (name, url, desc)
while giving fields names. Validation lives in backend.validate_data
(run `kelick check`); contact URLs additionally pass the strict
allowlist in actions.validate_action_url before any OS opener.
WhatsApp label never shows the number; company email is
hello@kelickhub.com.ng.
"""
from typing import NamedTuple


class Work(NamedTuple):
    name: str
    url: str
    description: str


class Price(NamedTuple):
    service: str
    price_ngn: int


class ContactAction(NamedTuple):
    url: str
    label: str


BIO = """Obi Emeka (Kelick) — AI/LLM agent specialist, cybersecurity, design.
Based in Mushin, Lagos, Nigeria. Computer Science graduate, YABATECH.
Runs KELICK and Kelick Tech Hub (kelickhub.com.ng): free C++/Linux teaching,
daily tech news, and websites/automation for businesses.
Bug bounty hunter and graphic designer since 2017. Author and musician."""

WORKS = [Work(*w) for w in [
    ("Kelick Tech Hub", "https://kelickhub.com.ng", "Free C++/Linux courses, 60 project ideas, daily tech news"),
    ("PR Guardian", "https://github.com/k3lick", "AI agent reviewing pull requests for security issues"),
    ("SentinAI Guardian", "https://github.com/k3lick", "Security guardrails for AI agents"),
    ("Okavango", "https://github.com/okavang0/Okavango", "Six-country African KYC/payments toolkit, Nigeria team"),
    ("Agensi skill packs", "https://agensi.io/creators/k3lick", "Reusable agent skills"),
    ("Kelingua", "https://kelickhub.com.ng", "Translator app, 305 languages"),
]]

WEBSITE_URL = "https://kelickhub.com.ng"
SERVICES_URL = "https://kelickhub.com.ng/services"
WHATSAPP_URL = (
    "https://wa.me/2348066048530"
    "?text=Hello%20Kelick%2C%20I%20need%20a%20website%20for%20my%20business."
)
EMAIL_URL = (
    "mailto:hello@kelickhub.com.ng"
    "?subject=Website%20for%20my%20business"
    "&body=Hello%20Kelick%2C%0A%0AI%20need%20a%20website%20for%20my%20business."
)

# One-tap actions: label -> (URL opened, text shown in the terminal).
CONTACT_ACTIONS = {
    "website": ContactAction(WEBSITE_URL, "kelickhub.com.ng"),
    "services": ContactAction(SERVICES_URL, "kelickhub.com.ng/services"),
    "whatsapp": ContactAction(WHATSAPP_URL, "Chat on WhatsApp"),
    "email": ContactAction(EMAIL_URL, "hello@kelickhub.com.ng"),
    "github": ContactAction("https://github.com/k3lick", "github.com/k3lick"),
    "youtube": ContactAction("https://www.youtube.com/@Kel_ick", "youtube.com/@Kel_ick"),
    "instagram": ContactAction("https://www.instagram.com/k3lick", "instagram.com/k3lick"),
    "tiktok": ContactAction("https://www.tiktok.com/@kelickhub", "tiktok.com/@kelickhub"),
    "x": ContactAction("https://x.com/obie22221", "x.com/obie22221"),
}

LINKS = {
    "Website": WEBSITE_URL,
    "Services": SERVICES_URL,
    "GitHub": "https://github.com/k3lick",
    "Profile repo": "https://github.com/k3lick/kelick",
    "YouTube": "https://www.youtube.com/@Kel_ick",
    "TikTok": "https://www.tiktok.com/@kelickhub",
    "Instagram": "https://www.instagram.com/k3lick",
    "LinkedIn": "https://www.linkedin.com/in/obi-emeka-1031b12b0",
    "X": "https://x.com/obie22221",
    "Selar": "https://selar.com/m/kelick",
    "Email": EMAIL_URL,
    "WhatsApp": WHATSAPP_URL,
}

PRICES = [Price(*p) for p in [
    ("Starter website", 75000), ("Business website", 150000),
    ("Catalogue / blog", 180000), ("School / clinic", 200000),
    ("Booking site", 250000), ("E-commerce", 300000),
    ("Custom build", 500000), ("Automation", 50000), ("Linux support", 25000),
]]
