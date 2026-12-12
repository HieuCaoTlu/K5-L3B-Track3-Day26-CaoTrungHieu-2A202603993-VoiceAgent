# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

Mô tả luồng từ âm thanh người dùng đến âm thanh trả lời, gồm transport, VAD, STT, LLM, tool,
TTS và nơi ghi transcript. Sửa sơ đồ nếu bạn thay đổi pipeline.

```text
Mic ─► WebRTC ─► VAD ─► STT ─► LLM ◄──► search_knowledge
                                │
Loa ◄── WebRTC ◄──────── TTS ◄──┘
```

Domain: kiến thức nền về Voice Agent và Pipecat (STT, TTS, VAD, độ trễ, ngắt lời, grounding, tuning). Người dùng mục tiêu là học viên mới làm quen với voice agent. Agent chỉ trả lời các câu có trong `knowledge/faq.md` (20 mục); mọi câu khác bị từ chối.

Transcript mỗi phiên ghi tại `logs/transcript-<session>.jsonl`.

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | OpenAI `gpt-4o-transcribe` | `AGENT_LANGUAGE=vi` | Chỉ cần một API key, hỗ trợ tiếng Việt |
| LLM | OpenAI `gpt-4.1-mini` | `temperature=0.3`, `max_tokens=300` (cấu hình chốt xem mục 4) | Model nhỏ, ra token đầu nhanh, hỗ trợ function calling |
| TTS | OpenAI `gpt-realtime-2.1-mini`, giọng `marin` | `TTS_SPEED=1.0` | Streaming, cùng một key với STT và LLM |
| VAD / turn-taking | Silero VAD + smart-turn | `VAD_STOP_SECS`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Giá trị khuyến nghị của Pipecat (xem mục 4) |
| Knowledge base | `knowledge/faq.md`, 20 mục, viết cho dự án này | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Tìm kiếm từ khoá có IDF, bỏ dấu tiếng Việt, chạy offline |

## 3. Grounding và an toàn

System prompt (`src/voice_agent/prompts.py`) yêu cầu:

- Với mọi câu hỏi kiến thức, phải gọi `search_knowledge` trước và chỉ dùng nội dung tool trả về.
- Khi tool trả `found=false`, nói "Xin lỗi, mình chưa có thông tin này trong tài liệu." rồi gợi ý chủ đề khác.
- Câu chào, cảm ơn, tạm biệt trả lời tự nhiên, không cần tool.
- Câu mơ hồ hoặc nghe không rõ thì hỏi lại một câu ngắn.
- Trả lời tối đa 3 câu ngắn, không markdown hay emoji vì sẽ được đọc thành tiếng.

`LLM_TEMPERATURE` thấp để giảm bịa. `.env` và API key không được commit và không ghi vào log.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (bấm giờ hoặc đọc TTFB
trong log). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`.env.example`) | TODO | TODO | TODO | TODO |
| 1 | TODO | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO | TODO |

Kết luận cấu hình chốt và trade-off: TODO

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | TODO |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | TODO |
| Người dùng ngắt lời | TODO | TODO |
| Provider lỗi 401/429/timeout | TODO | TODO |
| Người dùng im lặng lâu | TODO | TODO |

## 6. Reproducibility

TODO: phiên bản Python, `pipecat-ai`, model, lệnh chạy, phần cứng/mạng khi đo latency.
