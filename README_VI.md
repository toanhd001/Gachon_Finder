# 🦁 Gachon Finder Pro (Enterprise Edition)

Nền tảng tích hợp dành cho sinh viên Đại học Gachon: điều hướng trong khuôn viên trường, quản lý tài nguyên và hệ thống trao đổi sách giáo khoa tự động dựa trên thuật toán đồ thị.  
*(An integrated ecosystem for campus navigation, resource management, and automated textbook exchange using graph algorithms).*

[👉 Đọc bản tiếng Hàn tại đây](./README.md)

---

## 2. Các Module Chính & Đóng Góp Theo Thành Viên

### Chức năng và phân công nhóm

Dự án cuối kỳ môn **Cấu trúc dữ liệu và Giải thuật** (Đại học Gachon, 2026), xây dựng bằng **Python** và giao diện **Streamlit**. Mỗi thành viên phụ trách một module thuật toán riêng, tất cả được tích hợp trong một dashboard thống nhất.

### Member 1: Hệ thống điều hướng khuôn viên

**Campus Navigation**

- Mô hình hóa các tòa nhà và lộ trình di chuyển trong trường bằng cấu trúc **Graph**.
- Sử dụng thuật toán `Dijkstra` để tính đường đi ngắn nhất trong khuôn viên.
- Áp dụng `A* Search` để tối ưu hiệu năng tìm đường đến điểm đích.
- Người dùng chọn điểm xuất phát và điểm đến để xem lộ trình tối ưu theo thời gian thực.

### Member 2: Quản lý phòng học & ấn phẩm

**Room & Publication Management**

- Module quản lý phòng học, không gian học tập và thông tin ấn phẩm.
- Dùng `Hash Table` để tra cứu nhanh theo mã phòng.
- Dùng `Binary Search Tree (BST)` cho cấu trúc đặt chỗ và tìm kiếm tài nguyên.
- Dùng `Quick Sort` để sắp xếp theo sức chứa, trạng thái và các tiêu chí lọc khác.

### ⭐ Member 3: Hệ sinh thái trao đổi sách thông minh

**G-Barter: Nền tảng trao đổi sách giáo khoa dựa trên thuật toán**

> Đây là tính năng mở rộng cốt lõi của dự án: mô hình hóa nhu cầu trao đổi sách của nhiều sinh viên thành **Directed Graph** và tự động tìm các chu trình trao đổi khớp hoàn toàn.

#### Thuật toán cốt lõi

- `DFS Cycle Detection`: Tìm chu trình trao đổi khép kín bằng NetworkX
- `KMP Algorithm`: Tối ưu tìm kiếm chuỗi theo tên sách và từ khóa
- `Greedy Matching`: Ưu tiên ghép các yêu cầu trao đổi có khả năng thành công cao nhất
- `Directed Graph Modeling`: Biểu diễn quan hệ "có sách" và "muốn sách" của sinh viên bằng đồ thị có hướng

#### Mô tả module

Hệ thống mô hình hóa nhu cầu trao đổi đa bên thành đồ thị có hướng (`Directed Graph`) và tự động phát hiện các chu trình trao đổi khớp hoàn toàn. Ví dụ: sinh viên A muốn sách của B, B muốn sách của C, C muốn sách của A — hệ thống nhận diện đây là một chu trình trao đổi khép kín.

Nhờ đó, tỷ lệ ghép cặp cao hơn so với giao dịch 1:1 truyền thống, tạo nên hệ sinh thái trao đổi sách trong trường được tự động hóa bằng thuật toán.

---

## 3. Cài Đặt MySQL Database

### Hướng dẫn kết nối cơ sở dữ liệu — Member 3

Module `G-Barter` kết nối với **MySQL** để quản lý tài khoản sinh viên, sách đang có, sách mong muốn, yêu cầu trao đổi và kết quả ghép cặp. Giảng viên hoặc người chấm bài chỉ cần chỉnh cấu hình bên dưới cho đúng môi trường của mình rồi chạy ứng dụng.

### Bước 1: Khởi động MySQL Server

Chạy MySQL trên máy local hoặc server từ xa trước khi mở Streamlit.

```bash
# MySQL phải chạy trước khi khởi động ứng dụng
mysql --version
```

### Bước 2: Cấu hình thông tin đăng nhập

Sửa giá trị `DB_CONFIG` ở đầu file `modules/db_helper.py` cho khớp với MySQL của bạn.

```python
# modules/db_helper.py

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
}

DATABASE_NAME = "gachon_barter"
```

### Bước 3: Cấu hình bảo mật (khuyến nghị)

Khi nộp bài hoặc triển khai đánh giá, nên tách thông tin đăng nhập DB ra file `.env`.

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
MYSQL_DATABASE=gachon_barter
```

### Tính năng Auto-Seeding

Lần chạy đầu tiên, hệ thống tự động tạo dữ liệu 10 sinh viên ảo và thông tin sách giáo khoa trong MySQL.

- Tự tạo tài khoản sinh viên dùng thử
- Tự chèn dữ liệu sách IT tiếng Hàn
- Tự dựng các quan hệ trao đổi mẫu để kiểm tra chu trình đa bên
- Người chấm không cần chạy SQL script thủ công

---

## 4. Cài Đặt & Chạy Ứng Dụng

### Hướng dẫn cài đặt và khởi chạy

Thực hiện lần lượt các bước sau để chạy `Gachon Finder Pro` trên máy cá nhân.

### Điều kiện tiên quyết

- **Python 3.10 trở lên** (bắt buộc)
- **MySQL Server** (khi dùng module `G-Barter`)
- Máy phải có một trong các lệnh: `python3`, `py` hoặc `python` tùy hệ điều hành

| Hệ điều hành | Lệnh khuyến nghị |
| --- | --- |
| **Windows** | `py` (Python Launcher) |
| **macOS / Linux** | `python3` |

> Trên Windows, lệnh `python3` thường **không chạy được**. Hãy dùng `py` thay thế.

### Bước 1: Clone repository

```bash
git clone <URL_REPOSITORY_CỦA_BẠN>
cd Gachon_Finder
```

### Bước 2: Tạo và kích hoạt môi trường ảo

#### Windows (PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

#### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

#### Windows (Command Prompt)

```bat
py -m venv .venv
.venv\Scripts\activate.bat
```

### Bước 3: Cài đặt thư viện

```bash
pip install streamlit networkx mysql-connector-python
```

> Hoặc cài toàn bộ dependency một lần:

```bash
pip install -r requirements.txt
```

### Bước 4: Chạy ứng dụng

```bash
streamlit run main.py
```

Sau khi chạy, mở trình duyệt và truy cập:

```text
http://localhost:8501
```
