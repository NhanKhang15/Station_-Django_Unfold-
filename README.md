# Cài Django + Unfold, kết nối MySQL, tạo model Station và tùy biến Django Admin


1. Cài Python virtual environment
2. Cài Django và Django Unfold
3. Tạo project + app
4. Tạo database MySQL
5. Kết nối Django với MySQL
6. Tạo model `Station`
7. Đăng ký model vào admin bằng `unfold.admin.ModelAdmin`
8. Chạy migration + tạo superuser
9. Tùy biến dashboard
10. Tối ưu form thêm / sửa / xem chi tiết trong admin

---

## 1) Trước khi bắt đầu

Có sẵn:

- Python 3.12+  
- MySQL Server đang chạy  
- VS Code / PyCharm / terminal  
- Pip hoạt động bình thường  

---

## 2) Tạo thư mục project và virtual environment

```bash
mkdir test_unfold 
cd test_unfold
python -m venv venv
```

### Kích hoạt môi trường ảo

**Windows:**

```bash
venv\Scripts\activate
```

---

## 3) Cài Django + Unfold + MySQL driver


```bash
pip install django django-unfold mysqlclient
```

---

## 4) Tạo Django project và app

Tạo project tên `config` ngay tại thư mục hiện tại:

```bash
django-admin startproject config .
```

Tạo app tên `stations`:

```bash
python manage.py startapp stations
```

---

## 5) Tạo database MySQL

Mở MySQL CLI / MySQL Workbench rồi chạy:

```sql
-- Tạo database (nếu chưa có)
CREATE DATABASE vehicle_inspection;
USE vehicle_inspection;

-- Tạo table STATIONS
CREATE TABLE stations (
    id BIGINT(20) NOT NULL AUTO_INCREMENT,
    
    station_code VARCHAR(20) NOT NULL,
    station_name VARCHAR(200) NOT NULL,
    
    address LONGTEXT NOT NULL,
    phone VARCHAR(20) NOT NULL,
    
    email VARCHAR(254) DEFAULT NULL,
    
    latitude DECIMAL(10,7) DEFAULT NULL,
    longitude DECIMAL(10,7) DEFAULT NULL,
    
    capacity INT(11) NOT NULL DEFAULT 10,
    daily_capacity INT(11) NOT NULL DEFAULT 50,
    
    working_hours VARCHAR(50) DEFAULT NULL,
    
    open_time TIME(6) DEFAULT NULL,
    close_time TIME(6) DEFAULT NULL,
    
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    
    created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) 
        ON UPDATE CURRENT_TIMESTAMP(6),

    PRIMARY KEY (id),
    UNIQUE KEY station_code_unique (station_code)
);
```

Tạo user riêng cho Django:


---

## 6) Cấu hình `settings.py` cho Django + Unfold + MySQL

Mở file `config/settings.py`.

### 6.1 Sửa `INSTALLED_APPS`

```python
INSTALLED_APPS = [
    "unfold", # đặt trước django.contrib.admi

    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "shop",
]
```

### 6.2 Sửa `TEMPLATES`

Để custom dashboard, thêm thư mục `templates`:

```python
TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]
```

### 6.3 Sửa cấu hình database MySQL

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'vehicle_inspection',
        'USER': 'root',
        'PASSWORD': '1234567',
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```


### 6.4 Thêm cấu hình giao diện Unfold

Ở cuối `settings.py`, thêm:

```python
from django.templatetags.static import static

UNFOLD = {
    "SITE_TITLE": "Vehicle Inspection Admin",
    "SITE_HEADER": "Vehicle Inspection",
    "SITE_SUBHEADER": "Station Management Dashboard",
    "SITE_SYMBOL": "inventory",
    "SITE_URL": "/",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": False,
    "SHOW_BACK_BUTTON": True,
    "DASHBOARD_CALLBACK": "stations.views.dashboard_callback",
    "STYLES": [
        lambda request: static("css/admin_custom.css"),
    ],
}
```

> `STYLES` là optional. Nếu chưa có file CSS custom thì bạn có thể tạm bỏ phần này.

---

## 7) Cấu hình URL cho admin

Mở `config/urls.py`:

```python
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path('admin/', admin.site.urls),
]
```

---

## 8) Tạo model `Station`

Tạo model trong `shop/models.py` với các field: `station_code`, `station_name`, `address`, `phone`, `email`, `latitude`, `longitude`, `capacity`, `daily_capacity`, `working_hours`, `open_time`, `close_time`, `status`, `created_at`, `updated_at`.

- `db_table = "stations"` — ép Django dùng đúng tên bảng đã tạo trong MySQL
- `station_code` có `unique=True`
- `created_at` dùng `auto_now_add=True`, `updated_at` dùng `auto_now=True`
- `status` mặc định là `"active"`

> File: `shop/models.py`

---

## 9) Tạo migration và migrate

```bash
python manage.py makemigrations
python manage.py migrate
```

```bash
python manage.py migrate --fake
```

---

## 10) Tạo tài khoản admin

```bash
python manage.py createsuperuser
```

---

## 11) Đăng ký model vào admin với custom templates

Trong `shop/admin.py`, đăng ký `StationAdmin` kế thừa `admin.ModelAdmin` với:

- **Custom templates**: trỏ `change_list_template` và `change_form_template` vào file HTML tự thiết kế
- **`changelist_view`**: override để truyền thêm context (`total_stations`, `active_stations`, `inactive_stations`, `stations_list`)
- **Custom URL endpoints** qua `get_urls()`:
  - `add-station-ajax/` — thêm trạm mới qua AJAX
  - `delete-station-ajax/` — xóa trạm qua AJAX
  - `export-csv/` — xuất danh sách trạm ra file CSV
- **Validation** trong `add_station_ajax`: kiểm tra latitude (-90 đến 90), longitude (-180 đến 180), tự sinh `station_code` dạng `STN-XXXXXXXX`

> File: `shop/admin.py`

---

## 12) Thiết kế trang danh sách (change_list)

Tạo custom template `change_list.html` override giao diện mặc định, bao gồm:

- **Header**: tiêu đề "Quản lý trạm đăng kiểm" + nút Xuất CSV + nút Thêm trạm
- **Summary cards**: 3 card hiển thị tổng số trạm, đang hoạt động, ngừng hoạt động
- **Data table**: bảng danh sách trạm với cột ID, tên, địa chỉ, tọa độ, điện thoại, trạng thái, thao tác
- **Modal thêm trạm**: popup form để thêm trạm mới qua AJAX
- **Dark mode**: hỗ trợ Unfold dark theme


---

## 13) Thiết kế trang chi tiết / chỉnh sửa (change_form)

Tạo custom template `change_form.html` override form mặc định, bao gồm:

- **Hero header**: hiển thị mã trạm, tên, địa chỉ, badge trạng thái, nút quay lại + lịch sử
- **Info cards grid** (2×2): thông tin liên hệ, vị trí & tọa độ (có link Google Maps), công suất, trạng thái & thời gian
- **Edit form**: form chỉnh sửa với tất cả field, action bar (Xóa / Hủy / Lưu & Tiếp tục / Lưu)
- **JS**: copy giá trị từ custom form sang form Django gốc rồi submit

---

## 14) Chạy server và kiểm tra

```bash
python manage.py runserver
```

Truy cập: `http://127.0.0.1:8000/admin/`

### Checklist

- Đăng nhập vào `/admin` thành công
- Menu trái có **Stations**
- Trang danh sách có summary cards + bảng dữ liệu
- Nút **Thêm trạm** mở modal, submit qua AJAX
- Nút **Xuất CSV** tải file CSV
- Click vào tên trạm → trang chi tiết với hero header + info cards + form chỉnh sửa
- Lưu / Xóa trạm hoạt động bình thường
- Dark mode hiển thị đúng

