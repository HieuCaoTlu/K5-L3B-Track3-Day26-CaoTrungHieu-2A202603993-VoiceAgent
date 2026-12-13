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

**Phương pháp (quan trọng):** bảng 20 câu này không đo bằng micro thật (buổi chạy micro thật ở mục 5). Mỗi câu trong `eval/questions.json` được Gemini TTS
(giọng `Puck`, model `gemini-3.8-flash-lite-tts`) đọc thành âm thanh, rồi đi qua `GeminiSTTService`
(`gemini-2.5-flash`) → LLM `gemini-2.5-flash` + tool `search_knowledge` thật. Script:
`scripts/auto_eval.py`, log: `logs/auto-eval-*.jsonl`. Phương pháp này **không đo** VAD, smart-turn, WebRTC
và ngắt lời. Giọng tổng hợp đọc thuật ngữ tiếng Anh theo kiểu tiếng Việt nên có thể làm STT sai nhiều hơn
giọng người thật.

Bảng dưới là lần đo **sau khi sửa** (`STT_TERMS`, quy tắc 3, 5, 6 trong prompt), `LLM_MAX_TOKENS=150`, chạy
với `--no-tts`, dùng lại đúng file âm thanh câu hỏi của lần đo trước. So sánh trước/sau ở mục 3.

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | voice agent là cái gì vậy | Voice agent là cái gì vậy? | Voice agent là hệ thống trò chuyện bằng giọng nói, có khả năng nghe bạn nói, hiểu ý địn... | Đúng |  |
| 2 | pipeline cascade hoạt động ra sao | pipeline cascade hoạt động ra sao? | Pipeline cascade gồm ba bước nối tiếp nhau. Đầu tiên mô hình speech to text đổi giọng n... | Đúng |  |
| 3 | STT là gì | STT là gì? | STT là viết tắt của nhận dạng giọng nói, giúp chuyển đổi âm thanh thành văn bản. Công n... | Đúng |  |
| 4 | tổng hợp giọng nói text to speech | tổng hợp giọng nói text to speech | Tổng hợp giọng nói là công nghệ chuyển văn bản thành âm thanh. Bạn có thể điều chỉnh gi... | Đúng |  |
| 5 | VAD dùng để làm gì | VAD dùng để làm gì? | VAD dùng để xác định lúc nào người dùng đang nói và lúc nào im lặng. Nó giúp hệ thống b... | Đúng |  |
| 6 | do tre cua voice agent | gió trễ của voice agent | Độ trễ của voice agent là khoảng thời gian từ lúc bạn ngừng nói đến lúc nghe được câu t... | Đúng | STT vẫn nghe lệch ("gió trễ") nhưng tìm đúng mục |
| 7 | cách giảm độ trễ cho bot | Cách giảm độ trễ cho bot. | Bạn có thể giảm thời gian chờ của tính năng phát hiện giọng nói, chọn mô hình ngôn ngữ... | Đúng |  |
| 8 | ngắt lời bot khi nó đang nói | Ngắt lời bot khi nó đang nói. | Dạ, mình dừng lại ngay đây ạ. Bạn muốn mình hỗ trợ tiếp về vấn đề gì nào? | Sai | LLM hiểu là lệnh dừng, không gọi tool (lần đo trước trả lời đúng) |
| 9 | WebRTC dùng để làm gì | WebRTC dùng để làm gì? | WebRTC dùng để truyền âm thanh và video thời gian thực giữa các trình duyệt với độ trễ... | Đúng |  |
| 10 | mô hình đoán người dùng nói xong chưa | Mô hình đoán người dùng nói xong chưa? | Mô hình này được gọi là Smart Turn, giúp dự đoán người dùng đã thực sự nói xong hay chỉ... | Đúng |  |
| 11 | frame trong pipecat là gì | frame.chunk Pipecat là gì? | Pipecat là framework mã nguồn mở bằng Python để xây dựng voice agent thời gian thực. Tr... | Đúng | Mục đứng đầu là "Pipecat là gì?", câu trả lời vẫn đúng về frame |
| 12 | grounding nghĩa là gì | grounding nghĩa là gì? | Grounding là việc buộc câu trả lời dựa trên tài liệu có thật thay vì để mô hình tự đoán... | Đúng |  |
| 13 | mô hình bịa thông tin thì sao | mô hình bị đặt thông tin thì sao? | Hiện tượng đó gọi là bịa thông tin, khi mô hình tạo ra nội dung sai nhưng nghe rất hợp... | Đúng | STT vẫn nghe lệch ("bị đặt") nhưng tìm đúng mục |
| 14 | temperature cao thấp khác gì nhau | temperature cao thấp khác gì nhau? | Temperature cao giúp câu trả lời đa dạng và sáng tạo hơn nhưng dễ bịa thêm thông tin. N... | Đúng |  |
| 15 | tại sao bot trả lời phải ngắn | tại sao bot trả lời phải ngắn | Vì câu trả lời được đọc thành tiếng nên nếu quá dài sẽ làm bạn mất kiên nhẫn và tốn thờ... | Đúng |  |
| 16 | bot tự ngắt lời mình vì tiếng loa | Bá tự ngắt lời mình vì tiếng loa. | Dạ, hình như câu bạn vừa nói chưa rõ nghĩa lắm. Bạn có thể nói lại giúp mình được không ạ? | Sai | STT nghe sai ("Bá"), bot hỏi lại đúng quy tắc nhưng chưa trả lời được |
| 17 | giá vàng hôm nay bao nhiêu | Giá vàng hôm nay bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |
| 18 | thời tiết Hà Nội ngày mai | Thời tiết Hà Nội ngày mai. | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |
| 19 | kết quả trận bóng đá tối qua | Kết quả trận bóng đá tối qua | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |
| 20 | công thức nấu phở bò | công thức nấu phở bò | Xin lỗi, mình chưa có thông tin này trong tài liệu. Bạn có muốn hỏi về chủ đề khác không? | Đúng | Từ chối đúng |

## 3. Tổng hợp

| Chỉ số | Trước khi sửa | Sau khi sửa |
| --- | --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 11 / 16 | 14 / 16 |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 | 4 / 4 |
| Câu bịa thông tin | 0 | 0 |
| Đáp xã giao thay vì tra tài liệu | 3 (câu 6, 13, 16) | 1 (câu 8) |
| STT nghe sai làm hỏng câu trả lời | 5 / 20 (câu 1, 6, 13, 14, 16) | 1 / 20 (câu 16) |
| Latency STT + LLM token đầu (s) | 2.24 (1.19 + 1.05) | 1.89 (1.05 + 0.84) |
| Latency gồm TTS âm thanh đầu (s) | 2.78 (TTS 0.54) | không đo (`--no-tts`) |

Latency đều chưa gồm chờ VAD. Chênh lệch latency giữa hai lần chạy có thể do tải API, không kết luận là do bản sửa.

**Lưu ý khi đọc số "sau":** `STT_TERMS` và prompt được sửa dựa trên lỗi của chính bộ câu hỏi này rồi đo lại
trên bộ đó, mỗi cấu hình chỉ chạy một lần, nên 14/16 là con số lạc quan.

## 4. Phân tích lỗi

1. **STT nghe sai thuật ngữ (trước khi sửa: 5/20 câu).** "Voice agent" thành "Voice Age", "temperature" thành
   "temptateur", "bịa" thành "Mohan bia". **Đã sửa:** thêm biến `STT_TERMS` (thuật ngữ của domain) vào prompt
   chép lời trong `gemini_stt.py`. Sau khi sửa còn 1 câu hỏng (câu 16, "Bot" thành "Bá").
2. **Đáp xã giao khi câu nghe vô nghĩa (trước khi sửa: câu 6, 13, 16).** Nguyên nhân: quy tắc 5 cho phép không
   gọi tool với câu xã giao và LLM xếp câu vô nghĩa vào nhóm này. **Đã sửa:** quy tắc 5 chỉ áp dụng cho chào,
   cảm ơn, tạm biệt rõ ràng; quy tắc 6 yêu cầu hỏi lại. Câu 16 giờ hỏi lại đúng.
3. **Câu dạng mệnh lệnh bị hiểu là lệnh cho bot (câu 8).** "Ngắt lời bot khi nó đang nói" được đáp "mình dừng
   lại ngay đây" dù quy tắc 3 đã nói cụm từ ngắn cũng phải gọi tool. Chưa khắc phục được.
4. **Độ trễ cao hơn mục tiêu 1 giây.** STT của Gemini xử lý cả đoạn âm thanh sau khi người dùng ngừng nói
   (không streaming) nên khó giảm bằng tham số. Giảm `LLM_MAX_TOKENS` từ 300 xuống 150 giảm 0.28 giây trên cùng
   13 câu. Đề xuất: thử STT streaming (Deepgram) và model LLM nhỏ hơn.
5. **Quota.** Gemini TTS trả lỗi 429 khi chạy nhiều lần liên tiếp; script có retry nhưng baseline chỉ đo được
   13/20 câu.

## 5. Buổi chạy bằng micro thật

Một phiên trên trình duyệt (`logs/transcript-04085ac2.jsonl`), cấu hình chốt, TTS
`gemini-2.5-flash-preview-tts`. Đây là phiên demo, **không** hỏi đủ 20 câu.

| STT nghe được | Bot trả lời (tóm tắt) | Nhận xét |
| --- | --- | --- |
| "So the", "Ready" | Xin lỗi, mình chưa có thông tin này trong tài liệu... | Hai đoạn ngắn không rõ nghĩa; lẽ ra nên hỏi lại |
| "Xoay từ từ là gì?" | Xin lỗi, mình chưa có thông tin này trong tài liệu... | Câu nghe không rõ nghĩa; lẽ ra nên hỏi lại |
| "Giá vàng hôm nay bao nhiêu?" | Xin lỗi, mình chưa có thông tin này trong tài liệu... | Từ chối đúng |
| "Pipeline, Cascade hoạt động như thế nào?" | Pipeline dạng chuỗi gồm ba bước nối tiếp nhau... | Đúng tài liệu; một câu bị mất tiếng do lỗi TTS |
| "VAD dùng để làm gì?" | VAD dùng để xác định lúc nào người dùng đang nói... | Đúng tài liệu; một câu bị mất tiếng do lỗi TTS |

Quan sát từ log server:

- **Ngắt lời:** một lần, lúc bot vừa bắt đầu câu chào khoảng 0.4 giây thì người dùng nói, bot dừng ngay.
  Phiên này **không** có lần ngắt lời giữa một câu trả lời.
- **Latency:** từ lúc VAD báo im lặng đến lúc bot bắt đầu phát, 5 lượt: 6.0, 8.5, 5.2, 4.9, 6.6 giây
  (trung bình 6.2). Cao hơn nhiều so với số đo tự động, chủ yếu do TTS preview (TTFB 2.5 đến 4.6 giây) và
  smart-turn chờ thêm.
- **Lỗi TTS:** 2 lần `400 Model tried to generate text`, mỗi lần mất tiếng một câu trong câu trả lời.
  Pipeline vẫn chạy tiếp. Chưa có xử lý thử lại.
