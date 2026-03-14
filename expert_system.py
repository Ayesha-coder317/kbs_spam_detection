"""
SMS Spam Detection Expert System
Rule-based, forward-chaining, no machine learning.
"""

import re


# ---------------------------------------------------------------------------
# Step 1: Preprocessing
# ---------------------------------------------------------------------------

def preprocess(text: str) -> str:
    """Lowercase and strip non-alphanumeric characters (keep spaces)."""
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


# ---------------------------------------------------------------------------
# Step 2: Fact Extraction — populates Working Memory
# ---------------------------------------------------------------------------

URGENCY_KEYWORDS = [
    "urgent", "immediately", "expires", "expiring", "hurry", "limited time",
    "act now", "don't wait", "last chance", "today only", "respond now",
    "asap", "alert", "important notice", "deadline", "right now"
]

PRIZE_KEYWORDS = [
    "winner", "won", "win", "prize", "reward", "congratulations", "congrats",
    "selected", "lucky", "jackpot", "gift", "voucher", "lottery", "raffle",
    "free iphone", "free gift", "you have been chosen"
]

MONEY_TERMS = [
    "cash", "money", "£", "$", "€", "dollars", "pounds", "euros",
    "free", "bonus", "discount", "offer", "deal", "earn", "income",
    "investment", "profit", "salary", "compensation", "payment", "refund",
    "100%", "guaranteed", "no cost", "risk free"
]

ACTION_WORDS = [
    "click", "call", "text", "reply", "visit", "go to", "subscribe",
    "confirm", "verify", "redeem", "claim", "download", "open", "tap",
    "follow", "register", "enter", "submit", "provide", "send"
]

PERSONAL_INFO_KEYWORDS = [
    "bank account", "credit card", "debit card", "social security",
    "ssn", "password", "pin", "date of birth", "dob", "mother's maiden",
    "national insurance", "passport", "driving licence", "driving license",
    "account number", "sort code", "cvv", "billing details",
    "personal details", "identity", "id number"
]

LINK_PATTERNS = [
    r"http[s]?://",          # explicit URLs
    r"www\.",                # www links
    r"\b\w+\.(com|net|org|info|co|io|me|ly|gl|tk|cc|biz)\b",  # bare domains
    r"bit\.ly", r"tinyurl",  # common shorteners
    r"click here", r"click link", r"follow the link", r"visit link"
]


def _contains_any(text: str, keywords: list) -> bool:
    return any(kw in text for kw in keywords)


def _contains_link(text: str) -> bool:
    return any(re.search(pattern, text) for pattern in LINK_PATTERNS)


def extract_facts(clean_text: str) -> dict:
    """
    Analyse cleaned text and return a Working Memory dict of Boolean facts.
    """
    return {
        "has_urgency":       _contains_any(clean_text, URGENCY_KEYWORDS),
        "has_prize":         _contains_any(clean_text, PRIZE_KEYWORDS),
        "has_money":         _contains_any(clean_text, MONEY_TERMS),
        "has_action":        _contains_any(clean_text, ACTION_WORDS),
        "has_personal_info": _contains_any(clean_text, PERSONAL_INFO_KEYWORDS),
        "has_link":          _contains_link(clean_text),
    }


# ---------------------------------------------------------------------------
# Step 3: Rule Evaluation — Forward Chaining Knowledge Base
# ---------------------------------------------------------------------------

RULES = [
    {
        "id": "RULE_01",
        "condition": lambda f: f["has_urgency"] and f["has_link"],
        "label": "spam",
        "explanation": (
            "RULE_01 fired: Message contains urgent language combined with a "
            "suspicious link — a classic phishing pattern."
        ),
    },
    {
        "id": "RULE_02",
        "condition": lambda f: f["has_prize"] and f["has_action"],
        "label": "spam",
        "explanation": (
            "RULE_02 fired: Message claims the recipient has won a prize and "
            "prompts them to take an action — typical of prize scams."
        ),
    },
    {
        "id": "RULE_03",
        "condition": lambda f: f["has_money"] and f["has_action"],
        "label": "spam",
        "explanation": (
            "RULE_03 fired: Message combines money-related terms with a call "
            "to action — indicative of financial spam or fraud."
        ),
    },
    {
        "id": "RULE_04",
        "condition": lambda f: f["has_personal_info"],
        "label": "spam",
        "explanation": (
            "RULE_04 fired: Message requests personal or financial information "
            "— a strong indicator of a phishing or identity-theft attempt."
        ),
    },
    {
        "id": "RULE_05",
        "condition": lambda f: f["has_link"] and f["has_prize"],
        "label": "spam",
        "explanation": (
            "RULE_05 fired: Message pairs a prize claim with a link — "
            "commonly used to lure victims to malicious websites."
        ),
    },
    {
        "id": "RULE_06",
        "condition": lambda f: f["has_urgency"] and f["has_money"] and f["has_action"],
        "label": "spam",
        "explanation": (
            "RULE_06 fired: Message combines urgency, money terms, and an "
            "action demand — high-confidence spam with multiple spam signals."
        ),
    },
]


def evaluate_rules(facts: dict) -> tuple[str, str, str]:
    """
    Forward-chain through the knowledge base.
    Returns (label, rule_id, explanation).
    Defaults to ham if no rule fires.
    """
    for rule in RULES:
        if rule["condition"](facts):
            return rule["label"], rule["id"], rule["explanation"]

    return (
        "ham",
        "NONE",
        "No spam rules were triggered. Message appears to be legitimate.",
    )


# ---------------------------------------------------------------------------
# Main classify() function
# ---------------------------------------------------------------------------

def classify(text: str) -> dict:
    """
    Classify an SMS message as spam or ham.

    Returns:
        {
            "label":       "spam" | "ham",
            "rule_id":     "RULE_01" … "RULE_06" | "NONE",
            "explanation": <plain English reason>,
            "facts":       {<working memory dict>},
        }
    """
    clean_text = preprocess(text)
    facts = extract_facts(clean_text)
    label, rule_id, explanation = evaluate_rules(facts)

    return {
        "label": label,
        "rule_id": rule_id,
        "explanation": explanation,
        "facts": facts,
    }


# ---------------------------------------------------------------------------
# Quick manual test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    samples = [
        "URGENT: You have won a £1000 prize! Click http://win.example.com to claim now.",
        "Hey, are we still on for lunch tomorrow?",
        "Congratulations! You've been selected. Call us to redeem your reward.",
        "Please provide your bank account and sort code to receive your refund.",
        "Limited time offer — earn cash fast! Visit www.quickmoney.com today.",
    ]

    for sms in samples:
        result = classify(sms)
        print(f"SMS   : {sms}")
        print(f"Label : {result['label'].upper()}  [{result['rule_id']}]")
        print(f"Reason: {result['explanation']}")
        print(f"Facts : {result['facts']}")
        print("-" * 70)
