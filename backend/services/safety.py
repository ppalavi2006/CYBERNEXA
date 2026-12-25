import re


SENSITIVE_PATTERNS = [
    r"\b\d{4,6}\b",  # Possible OTP
    r"\b\d{12,19}\b",  # Possible card or account number
]


SAFETY_REMINDER = (
    "Never share your OTP, UPI PIN, password, CVV, "
    "or complete banking details with anyone."
)


class SafetyService:

    def check_message(self, message: str) -> dict:
        warnings = []

        for pattern in SENSITIVE_PATTERNS:
            if re.search(pattern, message):
                warnings.append(
                    "Your message may contain sensitive numerical information. "
                    "Avoid sharing OTPs, PINs, or banking details."
                )
                break

        return {
            "safe": len(warnings) == 0,
            "warnings": warnings,
            "reminder": SAFETY_REMINDER
        }

    def add_safety_reminder(self, response: str) -> str:
        return f"{response}\n\n{SAFETY_REMINDER}"