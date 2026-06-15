import openai
from vertexai.language_models import TextGenerationModel
import vertexai
from app.core.config import settings
import structlog

logger = structlog.get_logger(__name__)


class LLMService:
    def __init__(self):
        self.openai_client = (
            openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            if settings.OPENAI_API_KEY
            else None
        )

        try:
            vertexai.init(project=settings.PROJECT_ID, location=settings.VERTEX_REGION)
            self.vertex_model = TextGenerationModel.from_pretrained("text-bison@001")
        except Exception as e:
            logger.warning(
                f"Vertex AI initialization failed. Using mocked fallback. {e}"
            )
            self.vertex_model = None

    def ask_openai(self, prompt: str) -> str:
        if not self.openai_client:
            raise ValueError("OPENAI_API_KEY is not set. Cannot fulfill request.")

        response = self.openai_client.chat.completions.create(
            model="gpt-4",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful Data Engineering assistant.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return response.choices[0].message.content

    def ask_vertex(self, prompt: str) -> str:
        if not self.vertex_model:
            raise ValueError(
                "Vertex AI model is not initialized. Cannot fulfill request."
            )

        response = self.vertex_model.predict(
            prompt, temperature=0.2, max_output_tokens=1024
        )
        return response.text
