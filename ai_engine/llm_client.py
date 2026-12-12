import os

from google import genai
from google.genai import types
from dotenv import load_dotenv


class GeminiClient:

    def __init__(self):

        load_dotenv()

        self.api_key = os.getenv("GEMINI_API_KEY")

        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-2.5-flash"
        )

        if not self.api_key:
            raise ValueError(
                "GEMINI_API_KEY is missing in the .env file"
            )

        self.client = genai.Client(
            api_key=self.api_key
        )

    def generate_response(self, prompt, json_mode=False):

        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        config = types.GenerateContentConfig(
            temperature=0.2,
            response_mime_type=(
                "application/json"
                if json_mode
                else "text/plain"
            )
        )

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config
        )

        if not response.text:
            raise RuntimeError(
                "Gemini returned an empty response"
            )

        return response.text