class MockModel:
    def __init__(self):
        self.model_id = "mock-model"

    def generate(self, message: str, history: list | None = None) -> str:
        message_lower = message.lower()

        if any(word in message_lower for word in ["upi", "payment", "fraud", "money"]):
            return (
                "If you suspect a UPI or online payment fraud, contact "
                "1930 immediately and report the incident at "
                "https://cybercrime.gov.in/. Do not share your OTP, UPI PIN, "
                "or banking passwords with anyone."
            )

        if any(word in message_lower for word in ["refund", "consumer", "product", "complaint"]):
            return (
                "For consumer complaints involving defective products, "
                "refunds, or poor services, you can contact the National "
                "Consumer Helpline at https://consumerhelpline.gov.in/ "
                "or call 1915."
            )

        return (
            "Hello! I am CYBERNEXA, your consumer rights and cyber-safety "
            "assistant. Describe your issue, and I will help you understand "
            "the appropriate next steps."
        )