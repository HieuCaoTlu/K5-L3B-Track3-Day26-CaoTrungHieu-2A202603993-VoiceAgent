# Knowledge base mẫu — Voice Agent cơ bản

Mỗi mục bắt đầu bằng "## Câu hỏi". Phần bên dưới là câu trả lời mà agent được phép dùng.
Học viên thay file này bằng tài liệu của domain mình chọn (tối thiểu 15 mục).

## Voice agent là gì?
Voice agent là hệ thống trò chuyện bằng giọng nói: nghe người dùng nói, hiểu ý định, có thể gọi công cụ để lấy thông tin, rồi trả lời lại bằng giọng nói theo thời gian thực.

## Pipeline cascade STT LLM TTS hoạt động như thế nào?
Pipeline cascade gồm ba bước nối tiếp. Speech-to-Text chuyển giọng nói thành văn bản, mô hình ngôn ngữ LLM đọc văn bản và tạo câu trả lời, sau đó Text-to-Speech đọc câu trả lời thành giọng nói. Ưu điểm là dễ thay từng thành phần và dễ debug.

## Speech-to-Text STT là gì?
Speech-to-Text, hay nhận dạng giọng nói, là mô hình chuyển âm thanh thành văn bản. Ví dụ Whisper, GPT-4o Transcribe hoặc Deepgram Nova. Chất lượng STT ảnh hưởng trực tiếp tới việc agent hiểu đúng câu hỏi.

## Text-to-Speech TTS là gì?
Text-to-Speech là mô hình tổng hợp giọng nói từ văn bản. Có thể chỉnh giọng đọc, tốc độ và phong cách. TTS dạng streaming giúp phát âm thanh ngay khi có câu đầu tiên, giảm thời gian chờ.

## VAD phát hiện giọng nói là gì?
VAD, viết tắt của Voice Activity Detection, xác định lúc nào người dùng đang nói và lúc nào im lặng. Dự án này dùng Silero VAD. Tham số stop secs quyết định im lặng bao lâu thì coi là người dùng đã nói xong.

## Độ trễ latency trong voice agent là gì?
Độ trễ là khoảng thời gian từ lúc người dùng ngừng nói đến lúc nghe được âm thanh đầu tiên của bot. Hội thoại tự nhiên cần độ trễ dưới khoảng một giây. Độ trễ gồm thời gian chờ VAD, STT, thời gian ra token đầu tiên của LLM và thời gian ra âm thanh đầu tiên của TTS.

## Làm sao để giảm độ trễ?
Có thể giảm stop secs của VAD, chọn model LLM nhỏ và nhanh, giới hạn số token trả lời, dùng TTS streaming và đặt server gần người dùng. Đổi lại, stop secs quá nhỏ sẽ dễ cắt ngang khi người dùng ngập ngừng.

## Barge-in hay ngắt lời là gì?
Barge-in là khả năng người dùng nói chen ngang khi bot đang nói. Khi phát hiện người dùng nói, bot dừng phát âm thanh và lắng nghe câu mới. Trong dự án này bật tắt bằng biến ALLOW INTERRUPTIONS.

## Function calling giúp gì cho voice agent?
Function calling cho phép LLM gọi công cụ như tra cứu tài liệu, kiểm tra đơn hàng hay đặt lịch. Nhờ vậy câu trả lời dựa trên dữ liệu thật thay vì mô hình tự đoán, giảm hiện tượng bịa thông tin.

## Pipecat là gì?
Pipecat là framework mã nguồn mở bằng Python để xây dựng voice agent thời gian thực. Pipecat ghép các thành phần như transport, STT, LLM, TTS thành một pipeline và hỗ trợ nhiều nhà cung cấp dịch vụ khác nhau.

## WebRTC là gì và vì sao voice agent dùng nó?
WebRTC là công nghệ truyền âm thanh và video thời gian thực giữa trình duyệt và máy chủ hoặc giữa hai trình duyệt. Voice agent dùng WebRTC vì độ trễ thấp và trình duyệt hỗ trợ sẵn micro và loa. Dự án này dùng SmallWebRTC, kết nối trực tiếp giữa trình duyệt và bot, không cần máy chủ trung gian.

## Smart turn là gì?
Smart turn là mô hình dự đoán người dùng đã thật sự nói xong hay chỉ đang ngập ngừng. Sau khi VAD thấy im lặng, smart turn quyết định cuối cùng. Nếu cho rằng chưa xong, bot chờ thêm thay vì trả lời ngay, giúp giảm tình trạng cắt ngang lời người dùng.

## Pipeline và frame trong Pipecat là gì?
Frame là đơn vị dữ liệu chạy trong Pipecat, ví dụ khung âm thanh, khung văn bản hoặc khung lệnh ngắt. Pipeline là danh sách các processor nối tiếp nhau, mỗi processor nhận frame, xử lý rồi chuyển frame cho processor kế tiếp.

## Grounding là gì?
Grounding là việc buộc câu trả lời dựa trên tài liệu có thật thay vì để mô hình tự đoán. Trong dự án này, agent phải gọi tool search_knowledge và chỉ dùng nội dung tool trả về. Nếu không tìm thấy, agent từ chối lịch sự thay vì bịa.

## Hallucination hay bịa thông tin là gì?
Hallucination là khi mô hình ngôn ngữ tạo ra thông tin nghe hợp lý nhưng sai hoặc không có trong tài liệu. Cách giảm là dùng grounding bằng tool, đặt nhiệt độ thấp và yêu cầu trong prompt chỉ trả lời theo tài liệu.

## Nhiệt độ temperature của LLM ảnh hưởng gì?
Temperature điều khiển mức ngẫu nhiên của câu trả lời. Giá trị thấp từ 0 đến 0.3 cho câu trả lời ổn định và bám tài liệu. Giá trị cao thì tự nhiên và đa dạng hơn nhưng dễ sáng tác thêm.

## Vì sao câu trả lời của voice agent phải ngắn?
Câu trả lời được đọc thành tiếng nên dài sẽ làm người nghe mất kiên nhẫn và tốn thời gian tổng hợp giọng nói. Vì vậy prompt giới hạn tối đa ba câu ngắn, cấm dùng markdown, emoji hay danh sách vì TTS không đọc tự nhiên các ký hiệu đó.

## Tiếng vọng và tai nghe ảnh hưởng thế nào đến ngắt lời?
Nếu bot phát ra loa và micro thu lại tiếng đó, bot có thể tưởng người dùng đang nói và tự ngắt chính mình. Dùng tai nghe giúp tránh tình trạng này khi bật ngắt lời. Ở nơi ồn, có thể tăng ngưỡng VAD confidence hoặc tắt ngắt lời.

## Khi nào dùng Deepgram hoặc Cartesia thay cho OpenAI?
Deepgram là lựa chọn cho nhận dạng giọng nói dạng streaming, thường nhanh hơn. Cartesia là lựa chọn cho tổng hợp giọng nói với voice id riêng. Dự án cho đổi nhà cung cấp chỉ bằng biến trong file env, nhưng cần khoá API tương ứng và phải kiểm tra hỗ trợ tiếng Việt.

## Điểm tối thiểu KB MIN SCORE dùng để làm gì?
KB MIN SCORE là ngưỡng điểm từ 0 đến 1 để coi là tìm thấy mục tài liệu liên quan. Đặt cao thì agent từ chối nhiều hơn và an toàn hơn. Đặt thấp thì trả lời được nhiều câu hơn nhưng dễ lấy nhầm mục.
