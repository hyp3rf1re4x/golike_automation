# WARNING: GoLikeApp AND THIS TOOL IS ORIGINALLY MADE FOR VIETNAMESE, SO I WRITE THIS NOTE ONLY IN VIETNAMESE.
*Thiết bị được sử dụng làm tham chiếu: Redmi Note 7 (1080 x 2340, tỉ lệ 19.5:9).*\
**Trong giai đoạn đầu, hãy chạy trên máy tính và chạy qua ADB (có thể cắm dây hoặc sử dụng chế độ Wireless Debugging trên điện thoại), trong tương lai có thể cho tool này chạy độc lập.\
Nếu độ phân giải hay tỉ lệ màn hình khác so với thiết bị tham chiếu,  để cân lại vị trí các phím rồi sửa lại toạ độ các nút trong file coords.py để đảm bảo tool chạy tốt nhất.**

**Yêu cầu phần mềm: Python, càng mới càng tốt. Phiên bản mình đang dùng là 3.14.7.**

## Hướng dẫn sử dụng lần đầu:

**Windows:**
- Cài đặt ADB: [ADB](https://dl.google.com/android/repository/platform-tools-latest-windows.zip), giải nén rồi trỏ Command Prompt vào folder platform-tools hoặc chạy `pip install adb` trên Comnmand Prompt.
- Clone: `git clone https://github.com/hyp3rf1re4x/golike_automation` hoặc nhấn Code -> Download ZIP.
- Tải thư viện: `pip install -U -r requirements.txt`.
- Chạy file: `python main.py`.

**Chuẩn bị trên điện thoại:**
  - Từ Android 11 trở lên: Bật USB Debugging và Wireless debugging, vào Wireless debugging để lấy IP và PORT, nhập trên Command Prompt/Terminal như sau: `adb connect {IP}:{PORT}`.

  <img width="482" height="1081" alt="image" src="https://github.com/user-attachments/assets/f0251e70-4d7d-4559-90b2-d1044ac3d41f"/>

  - Android 10: Bật USB Debugging, cắm vào máy, chấp nhận ADB rồi nhập trên Command Prompt/Terminal như sau: `adb tcpip {PORT}`, PORT đặt tuỳ thích, khuyến khích đặt 4 số như 5555, sau đó tìm IP trên điện thoại bằng cách mở phần cài đặt chung trên điện thoại rồi nhập `adb connect {IP}:{PORT}`.
  - Từ Android 9 trở xuống: Mình không có máy để test nên cứ pull requests để mình cập nhật.

Mọi thông tin cần giải đáp, thắc mắc, đề xuất hoặc báo lỗi, vui lòng Pull requests, Create issues hoặc liên hệ qua [Facebook cá nhân của mình](https://www.facebook.com/daitan2007).
