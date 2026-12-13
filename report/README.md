# Báo cáo nộp bài

## Người nộp

- Họ tên và MSSV (hoặc tên nhóm): Cao Trung Hiếu - 2A202603993
- Lớp (L3A / L3B): L3B
- Domain đã chọn: Voice Agent và Pipecat

## Video demo

Dài 1–2 phút, có đủ: một câu trả lời đúng, một câu ngoài phạm vi bị từ chối, một lần ngắt lời bot.
Đặt quyền *Bất kỳ ai có đường liên kết đều xem được*.

Link video: <https://drive.google.com/file/d/1HaJEFLFcDf6Tcr7WWhasnw0GjVjJVjXc/view?usp=sharing>

## Khai báo sử dụng AI

| Công cụ | Dùng cho phần nào |
| --- | --- |
| Trợ lý AI dạng LLM | Hỗ trợ viết code, knowledge base, bộ câu hỏi eval và khung tài liệu. Số liệu latency và kết quả end-to-end do script `scripts/auto_eval.py` đo thật (giọng tổng hợp, không dùng micro, không đo VAD và ngắt lời); cách đo ghi trong `docs/EVALUATION.md` và `ARCHITECTURE.md` mục 4. |
| Claude Code | Sửa prompt, thêm `STT_TERMS` và test, chạy đo lại bằng `scripts/auto_eval.py`, cập nhật tài liệu. |

Không dùng AI thì ghi "Không sử dụng".
