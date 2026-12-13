# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn từ khoá chưa hoàn thiện.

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
| STT | Gemini `gemini-2.5-flash` (`gemini_stt.py`) | `AGENT_LANGUAGE=vi`, `STT_TERMS` | Chỉ cần một `GEMINI_API_KEY`, hỗ trợ tiếng Việt |
| LLM | Gemini `gemini-2.5-flash` | `temperature=0.3`, `max_tokens=300` (cấu hình chốt xem mục 4) | Model nhỏ, ra token đầu nhanh, hỗ trợ function calling |
| TTS | Gemini TTS, giọng `Kore`. Đo số liệu mục 4 bằng `gemini-3.8-flash-lite-tts` (mặc định của Pipecat); video demo dùng `gemini-2.5-flash-preview-tts` | `TTS_MODEL`; `TTS_INSTRUCTIONS` chỉ có tác dụng với model 3.8 | Streaming, cùng một key với STT và LLM. Model 3.8 giới hạn 100 request/ngày/project kể cả Tier 1 và đã hết quota nên phải đổi model cho demo |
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
| 0 | Baseline (`LLM_MAX_TOKENS=300`, `KB_TOP_K=3`) | 3.00 (13 câu) | n/a | 9 / 13 | Chỉ đo được 13/20 câu do hết quota TTS |
| 1 | `LLM_MAX_TOKENS=150` | 2.78 (20 câu); 2.72 (13 câu đầu) | n/a | 11 / 16 | Nhanh nhất trên cùng 13 câu. Câu trả lời tối đa 3 câu nên không bị cắt |
| 2 | `KB_TOP_K=1` | 2.71 (20 câu); 2.79 (13 câu đầu) | n/a | 10 / 16 | Không hơn rõ rệt; mất 1 câu đúng so với cấu hình 1 do STT nghe khác |
| 3 | `LLM_MODEL=gemini-3.5-flash-lite` | không đo được | n/a | n/a | Chạy hai lần đều dừng vì hết quota TTS (429) |
| 4 | Cấu hình 1 + `STT_TERMS` + sửa prompt | 1.89 (chỉ STT + LLM; cấu hình 1 là 2.24) | n/a | 13 / 16 | Cấu hình 1 cùng cách tính là 11 / 16. Câu trả lời đúng tài liệu: 14 / 16 (xem `docs/EVALUATION.md`) |

Lưu ý: toàn bộ số liệu bảng này dùng TTS `gemini-3.8-flash-lite-tts`; video demo dùng TTS khác nên số liệu TTS không áp dụng trực tiếp cho video.

Cách đo: `scripts/auto_eval.py` (giọng tổng hợp, không dùng micro), latency = STT + LLM token đầu (gồm tool
call) + TTS âm thanh đầu, **chưa gồm VAD**. Cột "số lần bị cắt lời" không đo được bằng phương pháp này;
`VAD_STOP_SECS` chưa được thử vì cần micro. "Đúng" là mục tài liệu đứng đầu khớp `expect` (chỉ tính câu trong
phạm vi; baseline 13 câu đầu đều trong phạm vi).

Phiên micro thật (cấu hình 4, TTS preview): latency từ lúc VAD báo im lặng đến lúc bot phát trung bình 6.2 giây trên 5 lượt, cao hơn nhiều so với bảng (xem `docs/EVALUATION.md` mục 5).

Kết luận cấu hình chốt và trade-off: chốt cấu hình 4: `LLM_MAX_TOKENS=150`, giữ `KB_TOP_K=3`, bật `STT_TERMS`. Cấu hình 4 được chỉnh theo lỗi của chính bộ câu hỏi này nên kết quả lạc quan hơn thực tế. Chênh lệch giữa các cấu hình nhỏ (dưới 0.3 giây, mẫu 13–20 câu, một lần đo) nên chỉ là xu hướng, không phải kết luận chắc chắn. Độ trễ chủ yếu do STT (khoảng 1.1 giây) và LLM (khoảng 1.0 giây); trước khi sửa, sai sót chủ yếu đến từ STT chứ không phải retrieval. Trade-off: token ngắn hơn làm câu trả lời bị giới hạn nhưng prompt đã yêu cầu tối đa 3 câu.

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | 4/4 câu ngoài phạm vi bị từ chối đúng, cả trước và sau khi sửa prompt (đo tự động, giọng tổng hợp) |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn (quy tắc 6 trong prompt) | Sau khi sửa prompt: câu nghe sai duy nhất (câu 16) bot hỏi lại đúng (xem `docs/EVALUATION.md` mục 4) |
| Người dùng ngắt lời | Bot dừng phát ngay và nghe câu mới (`ALLOW_INTERRUPTIONS=true`) | Micro thật: ngắt được lúc bot vừa bắt đầu câu chào. Chưa thử ngắt giữa một câu trả lời |
| Provider lỗi 401/429/timeout | Báo lỗi rõ trong log; `voice-agent check --online` phát hiện key sai trước khi chạy | Gặp 429 thật ở Gemini TTS khi đo; script retry 8 lần vẫn thất bại. Pipeline thật (micro): 2 lỗi 400 từ TTS preview, mất tiếng 2 câu, pipeline vẫn chạy; chưa có thử lại |
| Người dùng im lặng lâu | Bot chờ, không tự nói; chưa có xử lý idle (bài nâng cao D) | Chưa kiểm tra (cần micro) |

## 6. Reproducibility

- Python 3.12.10, `pipecat-ai` 1.18.0, `pipecat-ai-prebuilt` 1.6.0.
- Model: STT và LLM `gemini-2.5-flash`, TTS `gemini-3.8-flash-lite-tts` (số liệu mục 4) và `gemini-2.5-flash-preview-tts` (video demo, đặt `TTS_MODEL=gemini-2.5-flash-preview-tts`). Latency TTS của hai model chưa so sánh với nhau.
- Cài đặt: `py -3 -m venv .venv`, `python -m pip install -e ".[dev]"`, sao chép `.env.example` thành `.env`.
- Chạy: `voice-agent run`, mở `http://localhost:7860/client`. Kiểm tra: `ruff check . && pytest -q && voice-agent eval`.
- Phần cứng, mạng, trình duyệt, tai nghe khi đo latency: Windows 11, Python 3.12.10, gọi trực tiếp Gemini API qua `scripts/auto_eval.py`; không dùng micro, tai nghe hay trình duyệt; không ghi lại cấu hình mạng.
