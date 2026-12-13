"""STT dùng Gemini API (chỉ cần GEMINI_API_KEY): gửi đoạn WAV cho model và nhận lại bản chép lời.

Pipecat chỉ có STT của Google Cloud (cần service account), nên lớp này bọc ``google-genai``.
"""

from __future__ import annotations

from collections.abc import AsyncGenerator
from dataclasses import dataclass

from pipecat.frames.frames import ErrorFrame, Frame, TranscriptionFrame
from pipecat.services.settings import STTSettings
from pipecat.services.stt_service import SegmentedSTTService
from pipecat.utils.time import time_now_iso8601

TRANSCRIBE_PROMPT = (
    "Chép lại chính xác lời nói trong đoạn âm thanh, bằng ngôn ngữ mã '{language}'. "
    "Chỉ trả về nội dung lời nói, không giải thích. Nếu không có lời nói thì trả về chuỗi rỗng."
)

TERMS_PROMPT = (
    " Người nói có thể dùng các thuật ngữ sau, hãy viết đúng chính tả khi nghe thấy, "
    "không tự thêm nếu không nghe thấy: {terms}."
)


def build_transcribe_prompt(language: str, terms: str = "") -> str:
    prompt = TRANSCRIBE_PROMPT.format(language=language)
    return prompt + TERMS_PROMPT.format(terms=terms) if terms else prompt


@dataclass
class GeminiSTTSettings(STTSettings):
    pass


class GeminiSTTService(SegmentedSTTService):
    Settings = GeminiSTTSettings
    _settings: Settings

    def __init__(
        self, *, api_key: str, settings: Settings | None = None, terms: str = "", **kwargs
    ):
        from google import genai

        defaults = self.Settings(model=None, language=None)
        if settings is not None:
            defaults.apply_update(settings)
        super().__init__(settings=defaults, **kwargs)
        self._client = genai.Client(api_key=api_key)
        self._terms = terms

    def can_generate_metrics(self) -> bool:
        return True

    async def _transcribe(self, audio: bytes) -> str:
        from google.genai import types

        language = self._settings.language
        code = getattr(language, "value", language) or "vi"
        response = await self._client.aio.models.generate_content(
            model=self._settings.model,
            contents=[
                types.Part.from_bytes(data=audio, mime_type="audio/wav"),
                build_transcribe_prompt(code, self._terms),
            ],
            config=types.GenerateContentConfig(temperature=0.0),
        )
        return (response.text or "").strip()

    async def run_stt(self, audio: bytes) -> AsyncGenerator[Frame | None, None]:
        try:
            await self.start_processing_metrics()
            text = await self._transcribe(audio)
            await self.stop_processing_metrics()
            if text:
                yield TranscriptionFrame(
                    text, self._user_id, time_now_iso8601(), language=self._settings.language
                )
        except Exception as exc:
            yield ErrorFrame(error=f"Gemini STT lỗi: {exc}")
