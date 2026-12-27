import re

# Match explicit OTP/PIN/CVV/card/account context rather than bare currency amounts
SENSITIVE_PATTERNS = [
    r"\b(?:otp|pin|cvv|mpin|upi\s*pin|passcode)\b[^\d]{0,10}\d{4,6}\b",
    r"\b\d{4,6}\b[^\d]{0,10}\b(?:otp|pin|cvv|mpin|upi\s*pin|passcode)\b",
    r"\b(?:card|acct|account|a/c)\s*(?:no\.?|number|#)?\s*[:\-]?\s*\d{12,19}\b",
    r"\b\d{13,19}\b",  # Typical card/account digit lengths (avoids 4-6 digit amounts)
]

CURRENCY_AMOUNT_PATTERN = re.compile(
    r"(?:₹|rs\.?|inr)\s*\d[\d,]*(?:\.\d+)?|\b\d[\d,]*(?:\.\d+)?\s*(?:rs\.?|inr|rupees?)\b",
    re.IGNORECASE,
)

SAFETY_REMINDER = (
    "Never share your OTP, UPI PIN, password, CVV, "
    "or complete banking details with anyone."
)


class SafetyService:

    def check_message(self, message: str) -> dict:
        warnings = []
        # Strip currency-labeled amounts before scanning for sensitive numbers
        sanitized = CURRENCY_AMOUNT_PATTERN.sub(" ", message)

        for pattern in SENSITIVE_PATTERNS:
            if re.search(pattern, sanitized, flags=re.IGNORECASE):
                warnings.append(
                    "Your message may contain sensitive numerical information. "
                    "Avoid sharing OTPs, PINs, or banking details."
                )
                break

        return {
            "safe": len(warnings) == 0,
            "warnings": warnings,
            "reminder": SAFETY_REMINDER,
        }

    def add_safety_reminder(self, response: str) -> str:
        return f"{response}\n\n{SAFETY_REMINDER}"