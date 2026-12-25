from backend.models.mock_model import MockModel


class InferenceService:
    def __init__(self):
        self.model = MockModel()

    def generate_response(
        self,
        message: str,
        history: list | None = None
    ) -> str:
        return self.model.generate(message, history)

    @property
    def model_id(self) -> str:
        return self.model.model_id