"""Smoke test phần Pipecat: dựng service và context mà không cần mạng hay mic.

Fail ở đây thường do (1) đổi provider mà chưa cập nhật services.py, hoặc
(2) nâng version Pipecat làm đổi API.
"""

from __future__ import annotations

import pytest

from voice_agent.config import ConfigError, load_config
from voice_agent.prompts import build_system_prompt
from voice_agent.services import build_llm, build_stt, build_tts, build_vad
from voice_agent.tools import SEARCH_KNOWLEDGE, knowledge_tool_schema, make_knowledge_handler


def test_bot_module_imports():
    import voice_agent.bot as bot

    assert callable(bot.bot)


@pytest.mark.parametrize(
    ("overrides", "stt_cls", "llm_cls", "tts_cls"),
    [
        ({}, "OpenAISTTService", "OpenAILLMService", "OpenAIRealtimeTTSService"),
        (
            {
                "LLM_PROVIDER": "anthropic",
                "ANTHROPIC_API_KEY": "sk-ant-test",
                "STT_PROVIDER": "deepgram",
                "DEEPGRAM_API_KEY": "dg-test",
                "STT_MODEL": "",
                "TTS_PROVIDER": "cartesia",
                "CARTESIA_API_KEY": "ck-test",
                "TTS_MODEL": "",
                "TTS_VOICE": "71a7ad14-091c-4e8e-a314-022ece01c121",
            },
            "DeepgramSTTService",
            "AnthropicLLMService",
            "CartesiaTTSService",
        ),
        (
            {
                "LLM_PROVIDER": "google",
                "STT_PROVIDER": "google",
                "TTS_PROVIDER": "google",
                "GEMINI_API_KEY": "gm-test",
                "LLM_MODEL": "",
                "STT_MODEL": "",
                "TTS_MODEL": "",
                "TTS_VOICE": "Kore",
            },
            "GeminiSTTService",
            "GoogleLLMService",
            "GeminiTTSService",
        ),
    ],
)
def test_service_factory(base_env, overrides, stt_cls, llm_cls, tts_cls):
    cfg = load_config({**base_env, **overrides})
    cfg.validate()
    assert type(build_stt(cfg)).__name__ == stt_cls
    assert type(build_llm(cfg, build_system_prompt(cfg))).__name__ == llm_cls
    assert type(build_tts(cfg)).__name__ == tts_cls
    assert build_vad(cfg) is not None


def test_openai_compatible_base_url(base_env):
    cfg = load_config({**base_env, "LLM_BASE_URL": "http://localhost:11434/v1"})
    llm = build_llm(cfg, "x")
    assert "localhost:11434" in str(llm._client.base_url)


def test_tool_registers_on_llm(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    llm = build_llm(cfg, "x")
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    llm.register_function(SEARCH_KNOWLEDGE, make_knowledge_handler(kb, cfg))
    assert llm.has_function(SEARCH_KNOWLEDGE)
    assert knowledge_tool_schema().name == SEARCH_KNOWLEDGE


async def test_tool_handler_returns_result(base_env):
    from voice_agent.knowledge import KnowledgeBase

    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    captured = {}

    class Params:
        arguments = {"query": "câu hỏi"}

        @staticmethod
        async def result_callback(result):
            captured.update(result)

    await make_knowledge_handler(kb, cfg)(Params())
    assert captured["found"] is True


def test_system_prompt_enforces_voice_and_grounding(base_env):
    prompt = build_system_prompt(load_config({**base_env, "AGENT_NAME": "Mai"}))
    assert "Mai" in prompt
    assert SEARCH_KNOWLEDGE in prompt
    assert "markdown" in prompt


def test_google_tts_rejects_openai_voice(base_env):
    cfg = load_config(
        {**base_env, "TTS_PROVIDER": "google", "GEMINI_API_KEY": "gm-test", "TTS_VOICE": "marin"}
    )
    with pytest.raises(ConfigError, match="TTS_VOICE"):
        cfg.validate()


def test_google_requires_gemini_key(base_env):
    cfg = load_config({**base_env, "LLM_PROVIDER": "google", "LLM_MODEL": ""})
    with pytest.raises(ConfigError, match="GEMINI_API_KEY"):
        cfg.validate()


async def test_gemini_stt_yields_transcription(base_env):
    from pipecat.frames.frames import ErrorFrame, TranscriptionFrame

    cfg = load_config(
        {**base_env, "STT_PROVIDER": "google", "GEMINI_API_KEY": "gm-test", "STT_MODEL": ""}
    )
    stt = build_stt(cfg)

    async def fake(_audio):
        return "độ trễ là gì"

    stt._transcribe = fake
    frames = [f async for f in stt.run_stt(b"wav")]
    assert isinstance(frames[0], TranscriptionFrame)
    assert frames[0].text == "độ trễ là gì"

    async def boom(_audio):
        raise RuntimeError("401")

    stt._transcribe = boom
    frames = [f async for f in stt.run_stt(b"wav")]
    assert isinstance(frames[0], ErrorFrame)


def test_stt_terms_reach_gemini_stt(base_env):
    from voice_agent.gemini_stt import build_transcribe_prompt

    env = base_env | {"STT_PROVIDER": "google", "GEMINI_API_KEY": "gm-test", "STT_TERMS": "Pipecat"}
    stt = build_stt(load_config(env))
    assert stt._terms == "Pipecat"
    assert "Pipecat" in build_transcribe_prompt("vi", stt._terms)
    assert "thuật ngữ" not in build_transcribe_prompt("vi")
