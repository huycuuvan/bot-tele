# Telegram Userbot for n8n

Đây là cầu nối Python giúp kết nối tài khoản Telegram cá nhân (Userbot) với n8n để tự động hóa quy trình.

## Cài đặt

1.  **Cài đặt Python**: Đảm bảo máy tính đã cài Python.
2.  **Cài đặt thư viện**:
    Chạy lệnh sau trong Terminal (hoặc CMD):
    ```bash
    pip install -r requirements.txt
    ```

## Cấu hình

1.  Mở file `.env` bằng Notepad hoặc VS Code.
2.  Điền các thông tin sau:
    *   `API_ID` và `API_HASH`: Lấy tại [https://my.telegram.org/apps](https://my.telegram.org/apps).
    *   `PHONE`: Số điện thoại đăng nhập Telegram (định dạng quốc tế, ví dụ: +84901234567).
    *   `N8N_WEBHOOK_URL`: URL Webhook của n8n (phải là phương thức POST).

## Chạy Bot

*   **Cách 1**: Chạy file `run.bat` (click đúp chuột).
*   **Cách 2**: Chạy lệnh trong Terminal:
    ```bash
    python main.py
    ```

## Lần đầu tiên chạy

Lần đầu chạy, cửa sổ Terminal sẽ yêu cầu bạn nhập:
1.  Số điện thoại (nếu chưa nhập trong .env hoặc script hỏi lại).
2.  Mã xác nhận gửi về Telegram.
3.  Mật khẩu xác thực 2 bước (nếu có).

Sau khi đăng nhập thành công, file `userbot_session.session` sẽ được tạo ra để lưu phiên đăng nhập.
