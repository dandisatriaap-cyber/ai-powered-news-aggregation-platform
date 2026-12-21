from __future__ import annotations

import json
import os
import re
from typing import Any

SECTOR_SIGNALS = {
    "Energy & Oil": ("oil", "crude", "natural gas", "lng", "pipeline", "opec", "energy", "electricity"),
    "Automotive & Transport": ("automotive", "auto", "vehicle", "car", "ev", "electric vehicle", "truck", "rail", "shipping", "airline"),
    "Manufacturing & Materials": ("steel", "aluminum", "aluminium", "lumber", "manufacturing", "factory", "industrial", "cement"),
    "Technology & Semiconductors": ("technology", "semiconductor", "chip", "artificial intelligence", "data centre", "data center", "telecom"),
    "Agriculture & Food": ("agriculture", "farm", "wheat", "corn", "soy", "food", "fertilizer", "grain"),
    "Finance & Banking": ("bank", "financial", "credit", "bond", "currency", "dollar", "interest rate", "stock market"),
    "Mining & Critical Minerals": ("mining", "critical mineral", "lithium", "copper", "nickel", "uranium", "rare earth"),
    "Defense & Aerospace": ("defense", "defence", "military", "weapon", "arms", "aerospace", "nato", "missile"),
    "Consumer & Retail": ("consumer", "retail", "household", "purchasing power", "grocery", "tariff"),
    "Construction & Real Estate": ("construction", "housing", "real estate", "mortgage", "building materials"),
}

WATCHLIST = {
    "Canada-US trade & CUSMA": ("canada", "united states", "u.s.", "cusma", "usmca", "tariff", "trade"),
    "Russia-Ukraine war": ("russia", "ukraine", "kremlin", "kyiv", "moscow", "frontline", "ceasefire"),
    "Russia-Europe relations": ("russia", "europe", "european union", "nato", "sanction", "sanctions"),
    "Global macroeconomy": ("inflation", "gdp", "recession", "interest rate", "central bank", "unemployment"),
    "Energy security": ("oil", "natural gas", "lng", "energy security", "pipeline", "opec"),
    "China-US strategic competition": ("china", "united states", "u.s.", "taiwan", "semiconductor", "export control"),
}


def _clean(value: str) -> str:
    return re.sub(r"<[^>]+>", " ", value or "").replace("&nbsp;", " ").strip()


def _ai_json(system_prompt: str, user_prompt: str) -> dict[str, Any] | None:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL") or None)
        response = client.chat.completions.create(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt[:14000]},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
        return json.loads(response.choices[0].message.content or "{}")
    except Exception:
        return None


def analyze_news(title: str, excerpt: str) -> dict[str, Any]:
    """Explain an individual story. AI is optional; fallback is deliberately cautious."""
    title, excerpt = _clean(title), _clean(excerpt)
    result = _ai_json(
        "You are a neutral geopolitical and macroeconomic research assistant. Analyze only the supplied headline and excerpt. Never invent facts, dates, quotes, casualty figures, or motives. Clearly label uncertainty. Return JSON with keys: summary (2-3 sentences), actors (array), interests (array), developments (array), implications (array), uncertainties (array), confidence (Low/Medium).",
        f"Headline: {title}\n\nPublisher excerpt: {excerpt}",
    )
    if result:
        return result
    return {
        "summary": excerpt[:650] or "The feed does not provide enough article text for a substantive summary. Open the original source for context.",
        "actors": ["Not reliably identifiable from the available excerpt"],
        "interests": ["Requires full article and independent corroboration"],
        "developments": ["The available feed metadata is insufficient to reconstruct the event."],
        "implications": ["Potential implications should not be inferred from a headline alone."],
        "uncertainties": ["Full article text, context, and independent sources have not been analyzed."],
        "confidence": "Low",
        "mode": "Conservative fallback (AI API not configured or unavailable)",
    }


def analyze_sector_impact(topic: str, articles: list[dict[str, Any]]) -> dict[str, Any]:
    """Map a user-defined event/topic to potentially exposed sectors."""
    combined = (topic + " " + " ".join(
        f"{a.get('title', '')} {a.get('summary', '')}" for a in articles[:30]
    )).lower()
    matched = []
    for sector, terms in SECTOR_SIGNALS.items():
        hits = [term for term in terms if term in combined]
        if hits:
            matched.append({"sector": sector, "signals": hits[:5]})

    evidence = "\n".join(
        f"- {a.get('title', '')} ({a.get('publisher', 'Unknown source')}): {_clean(a.get('summary', ''))[:350]}"
        for a in articles[:15]
    )
    result = _ai_json(
        "You are a cautious cross-sector risk analyst. Based only on the event description and supplied news excerpts, assess possible transmission channels. Do not claim causation or forecast precise market moves. Separate direct exposure from second-order effects. Return JSON keys: event_overview, direct_channels (array), sector_impacts (array of objects with sector, direction (Positive/Negative/Mixed/Unclear), mechanism, evidence, time_horizon (Short/Medium/Long)), macro_channels (array), watch_indicators (array), caveats (array).",
        f"Event/topic: {topic}\n\nNews evidence:\n{evidence or 'No matching articles currently stored.'}\n\nKeyword-detected sectors: {json.dumps(matched)}",
    )
    if result:
        result["mode"] = "AI-assisted analysis"
        return result
    return {
        "event_overview": f"Preliminary sector scan for: {topic}",
        "direct_channels": [
            "Trade barriers can affect landed costs, market access, and cross-border production.",
            "Sanctions or conflict can disrupt logistics, insurance, financing, and access to inputs.",
            "Policy uncertainty can delay investment and hiring."
        ],
        "sector_impacts": [
            {
                "sector": item["sector"],
                "direction": "Unclear",
                "mechanism": "Potential exposure inferred from matching terms; the direction and scale require article-level evidence.",
                "evidence": ", ".join(item["signals"]),
                "time_horizon": "Medium",
            } for item in matched
        ],
        "macro_channels": [
            "Possible effects on inflation through input and transport costs.",
            "Possible effects on growth through exports, investment, and consumer confidence.",
            "Possible currency, interest-rate, and fiscal-policy implications depending on the shock."
        ],
        "watch_indicators": ["Trade volumes and tariff announcements", "Commodity prices", "Inflation and central-bank guidance", "Employment and business investment"],
        "caveats": ["Rule-based screening, not a forecast or investment signal.", "No causal conclusion can be made from headlines alone.", "Check original reporting and primary data."],
        "mode": "Rule-based fallback (configure OPENAI_API_KEY for AI-assisted analysis)",
    }


def build_watchlist(articles: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Count stored stories matching named monitoring themes."""
    rows = []
    for label, terms in WATCHLIST.items():
        matches = []
        for article in articles:
            haystack = f"{article.get('title', '')} {article.get('summary', '')}".lower()
            if sum(1 for term in terms if term in haystack) >= 2:
                matches.append(article)
        rows.append({
            "topic": label,
            "count": len(matches),
            "latest": matches[0] if matches else None,
            "articles": matches[:8],
        })
    return rows
