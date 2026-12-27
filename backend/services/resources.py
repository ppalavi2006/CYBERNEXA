import json
from pathlib import Path


RESOURCE_FILE = (
    Path(__file__).resolve().parent.parent
    / "resources"
    / "official_resources.json"
)

CYBER_KEYWORDS = (
    "upi", "payment", "fraud", "scam", "otp", "bank", "phishing",
    "hack", "deposit", "refund email", "stock", "ipo", "aadhaar",
    "aadhar", "whatsapp", "link", "money", "debited", "stolen",
)
CONSUMER_KEYWORDS = (
    "refund", "consumer", "product", "defective", "delivery",
    "order", "warranty", "service", "complaint", "seller",
)


class ResourceService:
    def __init__(self):
        with open(RESOURCE_FILE, "r", encoding="utf-8") as file:
            self.resources = json.load(file)

    def get_all_sources(self) -> list[dict]:
        return [
            {"title": resource["name"], "url": resource["url"]}
            for resource in self.resources.values()
        ]

    def get_cybercrime_resource(self) -> dict:
        return self.resources["cybercrime"]

    def get_consumer_resource(self) -> dict:
        return self.resources["consumer"]

    def get_helpline_footer(self, user_message: str, model_reply: str) -> str:
        msg_lower = user_message.lower()
        reply_lower = model_reply.lower()
        lines = []

        if any(k in msg_lower for k in CYBER_KEYWORDS):
            cyber = self.resources.get("cybercrime")
            if cyber and ("1930" not in reply_lower and "cybercrime.gov.in" not in reply_lower):
                lines.append(
                    f"- **{cyber['name']}:** Call **{cyber['helpline']}** or report at {cyber['url']}"
                )

        if any(k in msg_lower for k in CONSUMER_KEYWORDS):
            consumer = self.resources.get("consumer")
            if consumer and ("1915" not in reply_lower and "consumerhelpline.gov.in" not in reply_lower):
                lines.append(
                    f"- **{consumer['name']}:** Call **{consumer['helpline']}** or visit {consumer['url']}"
                )

        if not lines:
            return ""

        return "\n\n**Official Indian Reporting Channels:**\n" + "\n".join(lines)