"""Đo tự động end-to-end không cần micro: Gemini TTS đọc câu hỏi -> Gemini STT -> LLM + tool -> TTS.

Dùng cùng prompt, tool, knowledge base và các model như pipeline thật. Không đo VAD, smart-turn,
WebRTC và ngắt lời (cần micro). Kết quả ghi ra logs/auto-eval-<tên>.jsonl.

    python scripts/auto_eval.py --name baseline [--llm-model M] [--max-tokens N]
        [--top-k K] [--limit N]
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import time
import wave
from dataclasses import replace
from pathlib import Path

from google import genai
from google.genai import types
from pipecat.services.google.utils import gemini_api_http_options

from voice_agent.config import PROJECT_ROOT, load_config
from voice_agent.evaluation import load_cases
from voice_agent.gemini_stt import GeminiSTTService
from voice_agent.knowledge import KnowledgeBase
from voice_agent.prompts import build_system_prompt
from voice_agent.tools import SEARCH_KNOWLEDGE, search_knowledge

TTS_MODEL = "gemini-3.8-flash-lite-tts"
AUDIO_CACHE = Path(__file__).resolve().parents[1] / "logs" / "audio-cache"
SEARCH_DECL = types.FunctionDeclaration(
    name=SEARCH_KNOWLEDGE,
    description="Tìm câu trả lời trong tài liệu nội bộ. Gọi tool này cho mọi câu hỏi kiến thức.",
    parameters=types.Schema(
        type="OBJECT",
        properties={"query": types.Schema(type="STRING")},
        required=["query"],
    ),
)


def to_wav(pcm: bytes, rate: int = 24000) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def tts_config(voice: str) -> types.GenerateContentConfig:
    return types.GenerateContentConfig(
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            language_code="vi-VN",
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice)
            ),
        ),
    )


async def synth(client, text: str, voice: str, retries: int = 8) -> tuple[bytes, float]:
    """Trả (pcm, giây tới chunk âm thanh đầu tiên)."""
    for attempt in range(retries):
        try:
            start = time.perf_counter()
            first = None
            pcm = bytearray()
            stream = await client.aio.models.generate_content_stream(
                model=TTS_MODEL,
                contents=[types.Content(role="user", parts=[types.Part(text=text)])],
                config=tts_config(voice),
            )
            async for chunk in stream:
                for part in (chunk.candidates[0].content.parts or []) if chunk.candidates else []:
                    if part.inline_data and part.inline_data.data:
                        if first is None:
                            first = time.perf_counter() - start
                        pcm.extend(part.inline_data.data)
            if pcm:
                return bytes(pcm), first or 0.0
        except Exception as exc:
            print(f"  TTS lỗi ({exc.__class__.__name__}: {str(exc)[:120]}), thử lại")
        await asyncio.sleep(12 * (attempt + 1))
    raise RuntimeError("TTS thất bại")


async def question_audio(client, idx: int, text: str, voice: str) -> bytes:
    AUDIO_CACHE.mkdir(parents=True, exist_ok=True)
    path = AUDIO_CACHE / f"q{idx:02d}.wav"
    if path.exists():
        return path.read_bytes()
    pcm, _ = await synth(client, text, voice)
    data = to_wav(pcm)
    path.write_bytes(data)
    return data


async def ask_llm(client, cfg, kb, system: str, question: str) -> dict:
    config = types.GenerateContentConfig(
        system_instruction=system,
        temperature=cfg.llm_temperature,
        max_output_tokens=cfg.llm_max_tokens,
        tools=[types.Tool(function_declarations=[SEARCH_DECL])],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    start = time.perf_counter()
    ttft = None
    called = None
    found = None
    answer = ""
    for _ in range(3):
        calls, texts, model_parts = [], [], []
        stream = await client.aio.models.generate_content_stream(
            model=cfg.model_for("llm"), contents=contents, config=config
        )
        async for chunk in stream:
            if not chunk.candidates or not chunk.candidates[0].content:
                continue
            for part in chunk.candidates[0].content.parts or []:
                model_parts.append(part)
                if part.function_call:
                    calls.append(part.function_call)
                elif part.text and not part.thought:
                    if ttft is None:
                        ttft = time.perf_counter() - start
                    texts.append(part.text)
        if not calls:
            answer = "".join(texts).strip()
            break
        contents.append(types.Content(role="model", parts=model_parts))
        responses = []
        for call in calls:
            called = str((call.args or {}).get("query", ""))
            result = search_knowledge(kb, cfg, called)
            found = result["found"]
            responses.append(types.Part.from_function_response(name=call.name, response=result))
        contents.append(types.Content(role="user", parts=responses))
    return {"answer": answer, "llm_ttft": ttft, "tool_query": called, "found": found}


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--llm-model", default="")
    ap.add_argument("--max-tokens", type=int, default=0)
    ap.add_argument("--top-k", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--user-voice", default="Puck")
    ap.add_argument("--no-tts", action="store_true", help="không đo TTS (tiết kiệm quota)")
    args = ap.parse_args()

    cfg = load_config()
    overrides = {}
    if args.llm_model:
        overrides["llm_model"] = args.llm_model
    if args.max_tokens:
        overrides["llm_max_tokens"] = args.max_tokens
    if args.top_k:
        overrides["kb_top_k"] = args.top_k
    cfg = replace(cfg, **overrides)
    cfg.validate()
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    system = build_system_prompt(cfg)
    client = genai.Client(api_key=cfg.api_key("google"), http_options=gemini_api_http_options(None))
    stt = GeminiSTTService(
        api_key=cfg.api_key("google"),
        terms=cfg.stt_terms,
        settings=GeminiSTTService.Settings(model=cfg.model_for("stt"), language="vi"),
    )
    cases = load_cases(PROJECT_ROOT / "eval" / "questions.json")
    if args.limit:
        cases = cases[: args.limit]

    out = PROJECT_ROOT / "logs" / f"auto-eval-{args.name}.jsonl"
    out.parent.mkdir(exist_ok=True)
    rows = []
    with out.open("w", encoding="utf-8") as fh:
        for i, case in enumerate(cases, 1):
            wav = await question_audio(client, i, case.question, args.user_voice)
            t0 = time.perf_counter()
            heard = await stt._transcribe(wav)
            stt_s = time.perf_counter() - t0
            llm = await ask_llm(client, cfg, kb, system, heard)
            tts_s = 0.0
            if llm["answer"] and not args.no_tts:
                _, tts_s = await synth(client, llm["answer"], cfg.tts_voice)
            row = {
                "n": i,
                "question": case.question,
                "expect": case.expect,
                "heard": heard,
                "answer": llm["answer"],
                "tool_query": llm["tool_query"],
                "found": llm["found"],
                "stt_s": round(stt_s, 2),
                "llm_ttft_s": round(llm["llm_ttft"] or 0, 2),
                "tts_first_audio_s": round(tts_s, 2),
            }
            row["latency_s"] = round(row["stt_s"] + row["llm_ttft_s"] + row["tts_first_audio_s"], 2)
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            fh.flush()
            rows.append(row)
            print(f"[{i}/{len(cases)}] {row['latency_s']}s | {heard!r} -> {llm['answer'][:70]!r}")
    avg = sum(r["latency_s"] for r in rows) / len(rows)
    print(
        f"\n{args.name}: {len(rows)} câu, latency trung bình {avg:.2f}s (STT+LLM+TTS, chưa gồm VAD)"
    )


if __name__ == "__main__":
    asyncio.run(main())
