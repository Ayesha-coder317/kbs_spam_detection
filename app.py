"""
SMS Spam Detection Expert System — Gradio UI
"""

import os
import gradio as gr
from dotenv import load_dotenv
from expert_system import classify

load_dotenv()

# ---------------------------------------------------------------------------
# Mistral second-opinion helper
# ---------------------------------------------------------------------------

def mistral_second_opinion(sms: str) -> str:
    """
    Call Mistral only when the rule system returns ham but ≥2 facts are True.
    Returns an empty string (silent skip) if the API key is not set.
    """
    api_key = os.getenv("MISTRAL_API_KEY")
    if not api_key or api_key == "your_key_here":
        return ""

    try:
        from mistralai import Mistral

        client = Mistral(api_key=api_key)
        prompt = (
            "You are a spam detection assistant. Analyse the following SMS message "
            "and respond with exactly one word: SPAM or HAM, followed by a single "
            "sentence explaining your reasoning.\n\n"
            f'SMS: "{sms}"'
        )
        response = client.chat.complete(
            model="mistral-small-latest",
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Mistral unavailable: {e}"


# ---------------------------------------------------------------------------
# Hardcoded test messages
# ---------------------------------------------------------------------------

TEST_MESSAGES = [
    "-- Select a test message --",
    "[SPAM] URGENT: You've won a £500 Tesco gift card! Click http://claim-now.tk to redeem before midnight.",
    "[SPAM] Congratulations! You have been selected for a free iPhone 15. Call 0800-PRIZE to claim your reward now.",
    "[SPAM] LIMITED TIME: Earn £3000 a week from home. Visit www.easyincome.biz and register today. Risk free!",
    "[SPAM] ALERT: Your bank account has been suspended. Provide your sort code and PIN at http://secure-bank.cc immediately.",
    "[SPAM] You have a pending refund of $120. Reply with your credit card details to receive payment within 24 hours.",
    "[HAM]  Hey! Are we still meeting for coffee at 3pm? Let me know if you need to reschedule.",
    "[HAM]  Your Amazon order #204-7823 has been dispatched and will arrive by Thursday. No action needed.",
    "[HAM]  Reminder: dentist appointment tomorrow at 10:30am. Reply CONFIRM to keep or CANCEL to reschedule.",
]


# ---------------------------------------------------------------------------
# Core classify callback
# ---------------------------------------------------------------------------

def run_classify(sms: str):
    if not sms.strip():
        return (
            "⚠️ Please enter an SMS message.",
            "", "", "", "", ""
        )

    result = classify(sms)
    label    = result["label"]
    rule_id  = result["rule_id"]
    explanation = result["explanation"]
    facts    = result["facts"]

    # --- Label badge ---
    if label == "spam":
        label_out = "🚨 SPAM"
    else:
        label_out = "✅ HAM"

    # --- Rule triggered ---
    rule_out = rule_id if rule_id != "NONE" else "NONE — no rule fired"

    # --- Facts breakdown ---
    fact_labels = {
        "has_urgency":       "Urgency keywords",
        "has_prize":         "Prize keywords",
        "has_money":         "Money terms",
        "has_action":        "Action words",
        "has_personal_info": "Personal info request",
        "has_link":          "Suspicious link",
    }
    facts_lines = [
        f"{'✅' if v else '❌'}  {fact_labels[k]}"
        for k, v in facts.items()
    ]
    facts_out = "\n".join(facts_lines)

    # --- Mistral second opinion (ham + ≥2 facts True) ---
    true_count = sum(facts.values())
    mistral_out = ""
    if label == "ham" and true_count >= 2:
        raw = mistral_second_opinion(sms)
        if raw:
            mistral_out = f"🤖 Mistral says:\n{raw}"

    return label_out, rule_out, explanation, facts_out, mistral_out


def load_test_message(choice: str) -> str:
    if choice.startswith("--"):
        return ""
    # Strip the [SPAM] / [HAM] tag prefix
    return choice.split("]  ", 1)[-1].split("] ", 1)[-1]


# ---------------------------------------------------------------------------
# Gradio UI
# ---------------------------------------------------------------------------

with gr.Blocks(title="SMS Spam Detection Expert System") as demo:

    gr.Markdown(
        """
        # 📱 SMS Spam Detection Expert System
        A **rule-based, forward-chaining** expert system — no machine learning.
        Enter an SMS message below (or pick a test message) and click **Classify**.
        """
    )

    # --- Input section ---
    with gr.Row():
        with gr.Column(scale=3):
            sms_input = gr.Textbox(
                label="SMS Message",
                placeholder="Type or paste an SMS message here…",
                lines=4,
            )
        with gr.Column(scale=1):
            test_dropdown = gr.Dropdown(
                choices=TEST_MESSAGES,
                value=TEST_MESSAGES[0],
                label="Load a test message",
            )
            classify_btn = gr.Button("🔍 Classify", variant="primary", size="lg")

    # --- Output section ---
    with gr.Row():
        label_out = gr.Textbox(label="Classification", interactive=False)
        rule_out  = gr.Textbox(label="Rule Triggered", interactive=False)

    explanation_out = gr.Textbox(
        label="Explanation",
        interactive=False,
        lines=2,
    )

    facts_out = gr.Textbox(
        label="Facts Breakdown (Working Memory)",
        interactive=False,
        lines=6,
    )

    mistral_out = gr.Textbox(
        label="Mistral Second Opinion (borderline HAM messages only)",
        interactive=False,
        lines=3,
        placeholder="Only shown when HAM is returned but 2+ spam signals were detected.",
    )

    # --- Pipeline explanation table ---
    gr.Markdown("---")
    gr.Markdown("## 🔬 How It Works — 3-Step Pipeline")
    gr.Dataframe(
        value=[
            [
                "1",
                "Preprocessing",
                "preprocess()",
                "Converts the raw SMS to lowercase and removes punctuation, "
                "leaving clean text ready for analysis.",
            ],
            [
                "2",
                "Fact Extraction",
                "extract_facts()",
                "Scans the cleaned text against curated keyword lists and link "
                "patterns. Produces a Working Memory dictionary of 6 Boolean facts: "
                "urgency, prize, money, action, personal-info, and link.",
            ],
            [
                "3",
                "Rule Evaluation",
                "evaluate_rules()",
                "Forward-chains through 6 IF-THEN production rules in priority order. "
                "Returns the first rule whose conditions match the facts, or HAM if "
                "none fire.",
            ],
        ],
        headers=["Step", "Stage", "Function", "Description"],
        interactive=False,
        wrap=True,
    )

    # --- Rule reference table ---
    gr.Markdown("## 📋 Knowledge Base — Production Rules")
    gr.Dataframe(
        value=[
            ["RULE_01", "Urgency + Link",                "SPAM", "Phishing pattern"],
            ["RULE_02", "Prize + Action",                "SPAM", "Prize scam"],
            ["RULE_03", "Money + Action",                "SPAM", "Financial spam / fraud"],
            ["RULE_04", "Personal Info Request",         "SPAM", "Identity theft / phishing"],
            ["RULE_05", "Link + Prize",                  "SPAM", "Malicious prize link"],
            ["RULE_06", "Urgency + Money + Action",      "SPAM", "High-confidence spam"],
            ["NONE",    "No conditions met",             "HAM",  "Legitimate message"],
        ],
        headers=["Rule ID", "Condition", "Label", "Category"],
        interactive=False,
        wrap=True,
    )

    # --- Event wiring ---
    test_dropdown.change(
        fn=load_test_message,
        inputs=test_dropdown,
        outputs=sms_input,
    )

    classify_btn.click(
        fn=run_classify,
        inputs=sms_input,
        outputs=[label_out, rule_out, explanation_out, facts_out, mistral_out],
    )

    sms_input.submit(
        fn=run_classify,
        inputs=sms_input,
        outputs=[label_out, rule_out, explanation_out, facts_out, mistral_out],
    )


if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft())
