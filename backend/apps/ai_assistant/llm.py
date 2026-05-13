import openai
import requests
from django.conf import settings
from typing import List, Dict, Generator

class AIProvider:
    def __init__(self, provider: str = None):
        self.provider = provider or getattr(settings, 'AI_PROVIDER', 'openai')
        if self.provider == 'openai':
            openai.api_key = settings.OPENAI_API_KEY

    def stream_chat(self, messages: List[Dict[str, str]], system_prompt: str = None) -> Generator[str, None, None]:
        """Yield tokens one by one for streaming response."""
        if self.provider == 'openai':
            return self._stream_openai(messages, system_prompt)
        elif self.provider == 'gemini':
            return self._stream_gemini(messages, system_prompt)
        else:
            raise ValueError(f"Unknown AI provider: {self.provider}")

    def _stream_openai(self, messages, system_prompt):
        prepared = []
        if system_prompt:
            prepared.append({"role": "system", "content": system_prompt})
        prepared.extend(messages)
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=prepared,
            stream=True,
            temperature=0.7
        )
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.get('content'):
                yield chunk.choices[0].delta.content

    def _stream_gemini(self, messages, system_prompt):
        # Gemini does not support native streaming via REST easily;
        # but we can simulate by generating full response and splitting.
        # For production, use Gemini's streaming API (requires async).
        # Here we provide a working fallback that yields chunks.
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent?key={settings.GEMINI_API_KEY}"
        # Convert messages to Gemini format
        contents = []
        for msg in messages:
            contents.append({"role": msg["role"], "parts": [{"text": msg["content"]}]})
        payload = {"contents": contents}
        response = requests.post(url, json=payload)
        data = response.json()
        full_text = data['candidates'][0]['content']['parts'][0]['text']
        # Yield in small chunks for streaming effect
        chunk_size = 10
        for i in range(0, len(full_text), chunk_size):
            yield full_text[i:i+chunk_size]