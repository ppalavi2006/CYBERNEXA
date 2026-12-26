import threading
from backend.config import settings
from backend.models.mock_model import MockModel
from backend.services.resources import ResourceService


class InferenceService:
    def __init__(self):
        self.resources = ResourceService()
        self.default_provider = settings.MODEL_PROVIDER.lower().strip()
        self._lock = threading.Lock()
        self._models: dict[str, object] = {}

        # Pre-instantiate lightweight mock so health/fallback checks are instant
        self._models["mock"] = MockModel()
        if self.default_provider in {"base", "lora"}:
            self._models[self.default_provider] = self._build_model(self.default_provider)

    def _build_model(self, provider: str):
        normalized = provider.lower().strip()
        if normalized == "mock":
            return MockModel()

        if normalized in {"base", "lora"}:
            from backend.models.lora_model import LoRAModel

            adapter_path = (
                settings.MODEL_ADAPTER_PATH if normalized == "lora" else None
            )
            return LoRAModel(
                base_model_id=settings.MODEL_ID,
                adapter_path=adapter_path,
                mode=normalized,
            )

        raise ValueError(
            f"Unsupported model provider '{provider}'. Expected 'base', 'lora', or 'mock'."
        )

    def _get_model(self, provider: str | None = None):
        target = (provider or self.default_provider).lower().strip()
        if target not in {"base", "lora", "mock"}:
            raise ValueError(
                f"Unsupported model provider '{provider}'. Expected 'base', 'lora', or 'mock'."
            )

        with self._lock:
            if target not in self._models:
                # Lazy-load the second model on demand so CPU memory isn't doubled at startup
                self._models[target] = self._build_model(target)
            return self._models[target]

    def generate_response(
        self,
        message: str,
        history: list | None = None,
        provider: str | None = None,
    ) -> tuple[str, str]:
        model = self._get_model(provider)
        reply = model.generate(message, history)
        footer = self.resources.get_helpline_footer(message, reply)
        return f"{reply}{footer}", model.model_id

    @property
    def model_id(self) -> str:
        model = self._get_model(self.default_provider)
        return model.model_id