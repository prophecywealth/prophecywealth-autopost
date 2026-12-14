"""Generate one "mindset of a trader" post (quote + caption) with Claude."""
import json
import re
import os
import random

import anthropic

MODEL = os.environ.get("CLAUDE_MODEL", "claude-sonnet-5-5")

TRADER_THEMES = [
    "discipline and following your trading plan",
    "patience and waiting for your setup",
    "accepting losses as a cost of doing business",
    "risk management before profit",
    "controlling fear and greed",
    "avoiding revenge trading",
    "journaling and reviewing your trades",
    "process over outcome",
    "consistency beats big wins",
    "detaching self-worth from P&L",
    "the long game and compounding",
    "overtrading and knowing when to sit out",
]

ENTREPRENEUR_THEMES = [
    "taking calculated risks",
    "resilience after failure",
    "consistency and showing up daily",
    "long-term vision over quick wins",
    "managing cash and protecting your downside",
    "decisive action versus overthinking",
    "learning from customers and feedback",
    "focus and saying no to distractions",
    "building systems instead of relying on motivation",
    "patience while compounding effort",
    "owning your decisions and outcomes",
    "staying calm under pressure",
]

LOA_THEMES = [
    "clarity of intention and writing down what you want",
    "gratitude as a daily practice",
    "belief paired with consistent action",
    "visualizing the person you are becoming",
    "letting go of scarcity thinking",
    "aligning daily habits with your goals",
    "patience and trust while results take shape",
    "self-talk and the stories you repeat",
    "attracting opportunity by being prepared",
    "energy, focus and what you give attention to",
    "abundance mindset without entitlement",
    "acting as if: becoming the future version of you today",
]

AUDIENCES = {"trader": TRADER_THEMES, "entrepreneur": ENTREPRENEUR_THEMES, "law of attraction": LOA_THEMES}
ROTATION = ["trader", "entrepreneur", "law of attraction"]
LABELS = {"trader": "TRADER MINDSET", "entrepreneur": "ENTREPRENEUR MINDSET", "law of attraction": "LAW OF ATTRACTION"}
TOPICS = {
    "trader": "Topic: the mindset of a disciplined trader.",
    "entrepreneur": "Topic: the mindset of a disciplined entrepreneur.",
    "law of attraction": ("Topic: law of attraction and manifestation. Always pair belief and intention "
                          "with action, habits and preparation; never suggest wishing alone brings money or results."),
}

SYSTEM = """You write Instagram posts for Prophecy Wealth (@prophecywealth), a brand teaching the
mindset of disciplined traders and entrepreneurs, plus law of attraction / manifestation.
Voice: calm, confident, mentor-like. No hype, no promises of profits, no financial advice,
no specific tickers or price predictions. Original wording only (never quote real people).
Return ONLY JSON with keys:
  "quote":    a punchy line for the image, max 18 words
  "caption":  2-4 short paragraphs expanding the idea, ending with a question to drive comments
              (no disclaimer and no hashtags in the caption; those are added automatically)
  "hashtags": 10-15 hashtags relevant to THIS post's topic only, as a list of strings without '#'"""


def generate_post(audience: str | None = None, avoid: list[str] | None = None,
                  recent_themes: list[str] | None = None) -> dict:
    audience = audience or random.choice(list(AUDIENCES))
    theme = random.choice([t for t in AUDIENCES[audience] if t not in (recent_themes or [])]
                          or AUDIENCES[audience])
    prompt = f"{TOPICS[audience]} Theme: {theme}."
    if avoid:
        prompt += "\nDo not repeat these recent quotes:\n- " + "\n- ".join(avoid[-30:])
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=MODEL,
        max_tokens=1000,
        system=SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    text = msg.content[0].text.strip()
    text = text[text.find("{"): text.rfind("}") + 1]
    post = json.loads(text)
    post["theme"] = theme
    post["audience"] = audience
    return post


def full_caption(post: dict) -> str:
    tags = [re.sub(r"\W", "", t) for t in post["hashtags"]]
    tags = [t for t in tags if t]
    if post.get("audience") != "law of attraction":  # model tends to add these to every post
        tags = [t for t in tags if not any(w in t.lower() for w in ("lawofattraction", "manifest"))]
    tags = " ".join("#" + t for t in tags)
    disclaimer = "Educational content only. Not financial advice."
    return f"{post['caption']}\n\n{disclaimer}\n\n{tags}"[:2200]
