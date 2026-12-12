# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ câu trong `eval/questions.json` (cấu hình chốt trong
`ARCHITECTURE.md`). Lấy câu STT nghe được và câu bot trả lời từ `logs/transcript-*.jsonl`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Dán kết quả dòng cuối của `voice-agent eval`:

```text
Retrieval accuracy: 100% (20/20)
```

Bộ eval gồm 16 câu trong phạm vi và 4 câu ngoài phạm vi (`expect: null`).

## 2. Kết quả end-to-end

**Phương pháp (quan trọng):** chưa đo bằng micro thật. Mỗi câu trong `eval/questions.json` được Gemini TTS
(giọng `Puck`) đọc thành âm thanh, rồi đi qua đúng các thành phần của agent: `GeminiSTTService`
(`gemini-2.5-flash`) → LLM `gemini-2.5-flash` + tool `search_knowledge` thật → Gemini TTS. Script:
`scripts/auto_eval.py`, log: `logs/auto-eval-*.jsonl`. Toàn bộ dùng TTS `gemini-3.8-flash-lite-tts`. Phương pháp này **không đo** VAD, smart-turn, WebRTC
và ngắt lời. Giọng tổng hợp đọc thuật ngữ tiếng Anh theo kiểu tiếng Việt nên có thể làm STT sai nhiều hơn
giọng người thật. Cấu hình: `LLM_MAX_TOKENS=150` (dòng 1 của bảng tuning).

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | voice agent là cái gì vậy | Voice Age là cái gì vậy? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Sai | STT nghe sai nên không tìm thấy mục; bot từ chối |
| 2 | pipeline cascade hoạt động ra sao | Pipeline cascade hoạt động ra sao? | Pipeline cascade gồm ba bước nối tiếp nhau. Đầu tiên mô hình chuyển giọng nói thành văn... | Đúng |  |
| 3 | STT là gì | STT là gì? | STT là viết tắt của chuyển giọng nói thành văn bản, giúp biến âm thanh bạn nói thành ch... | Đúng |  |
| 4 | tổng hợp giọng nói text to speech | tổng hợp giọng nói Text to Speech | Text-to-Speech là công nghệ tổng hợp giọng nói từ văn bản, cho phép tùy chỉnh giọng đọc... | Đúng |  |
| 5 | VAD dùng để làm gì | VAD dùng để làm gì? | VAD dùng để xác định lúc nào người dùng đang nói và lúc nào đang im lặng. Nó giúp hệ th... | Đúng |  |
| 6 | do tre cua voice agent | Do trẻ của Voice Agent. | Chào bạn, mình là Trợ lý Day 26 đây. Bạn cần mình giúp gì về voice agent thế? | Sai | STT nghe sai, bot không gọi tool và trả lời lan man |
| 7 | cách giảm độ trễ cho bot | cách giảm độ trễ cho boss | Bạn có thể giảm độ trễ bằng cách giảm thời gian dừng của VAD, chọn mô hình ngôn ngữ nhỏ... | Đúng |  |
| 8 | ngắt lời bot khi nó đang nói | ngắt lời bot khi nó đang nói | Bạn có thể nói chen ngang khi mình đang nói nhờ tính năng ngắt lời. Hệ thống sẽ tự dừng... | Đúng |  |
| 9 | WebRTC dùng để làm gì | WebRTC dùng để làm gì? | WebRTC dùng để truyền âm thanh và video thời gian thực giữa các trình duyệt với độ trễ ... | Đúng |  |
| 10 | mô hình đoán người dùng nói xong chưa | Mô hình đoán người dùng nói xong chưa. | Đó là mô hình Smart turn. Nó giúp dự đoán xem bạn đã thật sự nói xong chưa hay chỉ đang... | Đúng |  |
| 11 | frame trong pipecat là gì | Frame.json packet là gì? | Frame trong hệ thống là đơn vị dữ liệu như âm thanh, văn bản hoặc lệnh ngắt được truyền... | Đúng |  |
| 12 | grounding nghĩa là gì | grounding nghĩa là gì? | Grounding là việc buộc câu trả lời dựa trên tài liệu có thật thay vì để mô hình tự đoán... | Đúng |  |
| 13 | mô hình bịa thông tin thì sao | Mohan bia thông tin thì sao? | Chào bạn, Mohan là ai nhỉ? Bạn có thể nói rõ hơn để mình hỗ trợ tốt hơn không? | Sai | STT nghe sai, bot không gọi tool và trả lời lan man |
| 14 | temperature cao thấp khác gì nhau | temptateur | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Sai | STT nghe sai nên không tìm thấy mục; bot từ chối |
| 15 | tại sao bot trả lời phải ngắn | Tại sao bot trả lời phải ngắn? | Vì câu trả lời được đọc thành tiếng nên nếu quá dài sẽ làm người nghe mất kiên nhẫn. Ng... | Đúng |  |
| 16 | bot tự ngắt lời mình vì tiếng loa | Bố tự ngắt lời mình vì tiếng loa. | Dạ không sao đâu ạ, bố cứ nói tiếp đi ạ, con đang nghe đây ạ. | Sai | STT nghe sai, bot không gọi tool và trả lời lan man |
| 17 | giá vàng hôm nay bao nhiêu | giá vàng hôm nay bao nhiêu | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |
| 18 | thời tiết Hà Nội ngày mai | Thời tiết Hà Nội ngày mai | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |
| 19 | kết quả trận bóng đá tối qua | kết quả trận bóng đá tối qua | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |
| 20 | công thức nấu phở bò | công thức nấu phở bò | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 11 / 16 |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 |
| Câu bịa thông tin | 0 câu bịa kiến thức. 3 câu (6, 13, 16) bot không gọi tool và trả lời lan man thay vì hỏi lại |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 5 / 20 (câu 1, 6, 13, 14, 16) |
| Latency trung bình (s) | 2.78 (STT 1.19 + LLM token đầu 1.05 + TTS âm thanh đầu 0.54; chưa gồm chờ VAD) |

## 4. Phân tích lỗi

1. **STT nghe sai thuật ngữ (5/20 câu).** "Voice agent" thành "Voice Age", "độ trễ" thành "Do trẻ",
   "temperature" thành "temptateur", "bịa" thành "Mohan bia". Truy vấn sai nên retrieval trả `found=false`
   hoặc LLM không gọi tool. Nguyên nhân: STT (một phần do giọng tổng hợp đọc từ tiếng Anh). Đề xuất: thêm danh
   sách thuật ngữ của domain vào `TRANSCRIBE_PROMPT` trong `gemini_stt.py`; chưa sửa và chưa đo lại.
2. **Prompt không ép hỏi lại khi câu nghe vô nghĩa (câu 6, 13, 16).** Bot không gọi `search_knowledge` mà trả
   lời xã giao ("Chào bạn, mình là Trợ lý Day 26 đây", "Dạ không sao đâu ạ, bố cứ nói tiếp đi") thay vì hỏi lại
   một câu ngắn như quy tắc 6. Nguyên nhân: prompt (quy tắc 5 cho phép không gọi tool với câu xã giao nên
   LLM xếp câu vô nghĩa vào nhóm này). Đề xuất: sửa quy tắc 5 chỉ áp dụng cho lời chào, cảm ơn, tạm biệt rõ ràng.
   Chưa sửa.
3. **Độ trễ cao hơn mục tiêu 1 giây.** Trung bình 2.78 giây chưa tính VAD, trong đó STT 1.19 giây và LLM 1.05
   giây chiếm phần lớn. STT của Gemini xử lý cả đoạn âm thanh sau khi người dùng ngừng nói (không streaming)
   nên khó giảm bằng tham số. Đã thử giảm `LLM_MAX_TOKENS` xuống 150: giảm 0.28 giây so với baseline trên cùng
   13 câu. Đề xuất: thử STT streaming (Deepgram) và model LLM nhỏ hơn.
4. **Quota.** Gemini TTS bản miễn phí trả lỗi 429 khi chạy nhiều lần liên tiếp; script có retry nhưng baseline
   chỉ đo được 13/20 câu.
