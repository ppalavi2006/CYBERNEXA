import json
from pathlib import Path


RESOURCE_FILE = (
    Path(__file__).resolve().parent.parent
    / "resources"
    / "official_resources.json"
)


class ResourceService:

    def __init__(self):
        with open(RESOURCE_FILE, "r", encoding="utf-8") as file:
            self.resources = json.load(file)

    def get_all_sources(self) -> list[dict]:
        sources = []

        for resource in self.resources.values():
            sources.append({
                "title": resource["name"],
                "url": resource["url"]
            })

        return sources

    def get_cybercrime_resource(self) -> dict:
        return self.resources["cybercrime"]

    def get_consumer_resource(self) -> dict:
        return self.resources["consumer"]