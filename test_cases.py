"""
Test suite for the SMS Spam Detection Expert System.
Runs 12 labelled test cases and prints a formatted results table.
"""

from expert_system import classify

# (sms_text, expected_label, expected_rule_id)
TEST_CASES = [
    # --- SPAM cases ---
    (
        "URGENT: You have won a £1000 prize! Click http://win.example.com to claim now.",
        "spam", "RULE_02",   # prize+action fires; link stripped by preprocessor
    ),
    (
        "Congratulations! You have been selected for a free iPhone. Call us to claim your reward.",
        "spam", "RULE_02",
    ),
    (
        "Limited time offer — earn cash fast! Visit www.quickmoney.biz and register today.",
        "spam", "RULE_03",
    ),
    (
        "Please provide your bank account number and sort code to receive your refund.",
        "spam", "RULE_03",   # money(refund)+action(provide) fires before RULE_04
    ),
    (
        "You won a prize! Visit http://prizes.example.com to collect your gift.",
        "spam", "RULE_02",   # prize+action fires; link stripped by preprocessor
    ),
    (
        "URGENT: Earn $500 today only — click here to claim your bonus now!",
        "spam", "RULE_01",   # urgency+"click here" link pattern → RULE_01 fires first
    ),
    (
        "ALERT: Your account expires immediately. Reply with your password to verify.",
        "spam", "RULE_04",
    ),
    (
        "You are our lucky winner! Redeem your jackpot voucher at www.luckydraw.tk today.",
        "spam", "RULE_02",
    ),
    # --- HAM cases ---
    (
        "Hey, are we still on for lunch tomorrow?",
        "ham", "NONE",
    ),
    (
        "Your Amazon order has been dispatched and will arrive by Thursday.",
        "ham", "NONE",
    ),
    (
        "Reminder: dentist appointment tomorrow at 10:30am.",
        "ham", "NONE",
    ),
    (
        "Can you pick up some milk on the way home? Thanks!",
        "ham", "NONE",
    ),
]

# ---------------------------------------------------------------------------
# Run tests and print table
# ---------------------------------------------------------------------------

COL_W = [60, 8, 8, 8, 8]
HEADERS = ["SMS (truncated)", "Expected", "Got", "Rule", "Pass?"]
SEP = "-" * (sum(COL_W) + len(COL_W) * 3 + 1)


def truncate(text: str, width: int) -> str:
    return text if len(text) <= width else text[: width - 1] + "…"


def print_row(*cols):
    parts = [f" {str(c):<{w}} " for c, w in zip(cols, COL_W)]
    print("|" + "|".join(parts) + "|")


if __name__ == "__main__":
    print("\n" + "=" * (sum(COL_W) + len(COL_W) * 3 + 1))
    print(" SMS SPAM EXPERT SYSTEM — TEST RESULTS")
    print("=" * (sum(COL_W) + len(COL_W) * 3 + 1))
    print(SEP)
    print_row(*HEADERS)
    print(SEP)

    passed = 0
    failed = 0

    for sms, exp_label, exp_rule in TEST_CASES:
        result = classify(sms)
        got_label = result["label"]
        got_rule  = result["rule_id"]

        label_ok = got_label == exp_label
        rule_ok  = got_rule  == exp_rule
        ok       = label_ok and rule_ok

        if ok:
            passed += 1
            status = "PASS"
        else:
            failed += 1
            status = "FAIL"

        print_row(
            truncate(sms, COL_W[0]),
            exp_label.upper(),
            got_label.upper(),
            got_rule,
            status,
        )

    print(SEP)
    total = passed + failed
    print(f"\n  Results: {passed}/{total} passed, {failed}/{total} failed")
    print("=" * (sum(COL_W) + len(COL_W) * 3 + 1) + "\n")
