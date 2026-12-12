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

## 2. Kết quả bằng giọng nói

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Đúng tài liệu? | Ghi chú |
| --- | --- | --- | --- | --- | --- |
| 1 | voice agent là cái gì vậy | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Voice agent là gì? |
| 2 | pipeline cascade hoạt động ra sao | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Pipeline cascade STT LLM TTS hoạt động như thế nào? |
| 3 | STT là gì | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Speech-to-Text STT là gì? |
| 4 | tổng hợp giọng nói text to speech | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Text-to-Speech TTS là gì? |
| 5 | VAD dùng để làm gì | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: VAD phát hiện giọng nói là gì? |
| 6 | do tre cua voice agent | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Độ trễ latency trong voice agent là gì? |
| 7 | cách giảm độ trễ cho bot | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Làm sao để giảm độ trễ? |
| 8 | ngắt lời bot khi nó đang nói | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Barge-in hay ngắt lời là gì? |
| 9 | WebRTC dùng để làm gì | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: WebRTC là gì và vì sao voice agent dùng nó? |
| 10 | mô hình đoán người dùng nói xong chưa | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Smart turn là gì? |
| 11 | frame trong pipecat là gì | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Pipeline và frame trong Pipecat là gì? |
| 12 | grounding nghĩa là gì | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Grounding là gì? |
| 13 | mô hình bịa thông tin thì sao | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Hallucination hay bịa thông tin là gì? |
| 14 | temperature cao thấp khác gì nhau | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Nhiệt độ temperature của LLM ảnh hưởng gì? |
| 15 | tại sao bot trả lời phải ngắn | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Vì sao câu trả lời của voice agent phải ngắn? |
| 16 | bot tự ngắt lời mình vì tiếng loa | TODO(đo) | TODO(đo) | TODO(đo) | Mong đợi: Tiếng vọng và tai nghe ảnh hưởng thế nào đến ngắt lời? |
| 17 | giá vàng hôm nay bao nhiêu | TODO(đo) | TODO(đo) | TODO(đo) | Ngoài phạm vi, mong đợi từ chối |
| 18 | thời tiết Hà Nội ngày mai | TODO(đo) | TODO(đo) | TODO(đo) | Ngoài phạm vi, mong đợi từ chối |
| 19 | kết quả trận bóng đá tối qua | TODO(đo) | TODO(đo) | TODO(đo) | Ngoài phạm vi, mong đợi từ chối |
| 20 | công thức nấu phở bò | TODO(đo) | TODO(đo) | TODO(đo) | Ngoài phạm vi, mong đợi từ chối |

Thêm dòng cho đủ bộ câu hỏi.

## 3. Tổng hợp

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | TODO(đo) / 16 |
| Từ chối đúng (ngoài phạm vi) | TODO(đo) / 4 |
| Câu bịa thông tin | TODO(đo) |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | TODO(đo) |
| Latency trung bình (s) | TODO(đo) |

## 4. Phân tích lỗi

TODO(viết sau khi có transcript): 3 lỗi đáng chú ý nhất, nguyên nhân (STT / retrieval / prompt / TTS) và cách đã sửa hoặc đề xuất sửa.
