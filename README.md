# Video Subtitle Generator - Microservices Architecture

این پروژه یک سیستم تولید زیرنویس ویدیو است که از معماری Microservices استفاده می‌کند.

## معماری سیستم

سیستم شامل ۵ سرویس جداگانه است:

### 1. Video Processing Service (Port 5001)
- مسئول پردازش ویدیو
- آپلود و ذخیره ویدیو
- استخراج صوت از ویدیو
- تبدیل فرمت ویدیو (عمودی/افقی)
- افزودن موسیقی پس‌زمینه

### 2. Transcription Service (Port 5002)
- رونویسی صوت با استفاده از API خارجی
- پردازش نتایج رونویسی
- استخراج کلمات با timestamp

### 3. Alignment Service (Port 5003)
- هم‌ترازی کلمات با فایل صوتی
- استفاده از کتابخانه Aeneas
- بهبود دقت timing کلمات

### 4. Subtitle Rendering Service (Port 5004)
- رندر کردن زیرنویس روی ویدیو
- ایجاد افکت کارائوکه
- تنظیمات فونت و موقعیت زیرنویس

### 5. API Gateway / Frontend (Port 8501)
- رابط کاربری Streamlit
- هماهنگی بین سرویس‌ها
- مدیریت workflow کلی

## نحوه اجرا

### اجرای تمام سرویس‌ها با یک دستور:
```bash
cd microservices
./start_services.sh
```

### اجرای دستی هر سرویس:

#### Video Processing Service:
```bash
cd video_processing/video_processing_service
source venv/bin/activate
export FLASK_RUN_PORT=5001
python src/main.py
```

#### Transcription Service:
```bash
cd transcription/transcription_service
source venv/bin/activate
export FLASK_RUN_PORT=5002
python src/main.py
```

#### Alignment Service:
```bash
cd alignment/alignment_service
source venv/bin/activate
export FLASK_RUN_PORT=5003
python src/main.py
```

#### Subtitle Rendering Service:
```bash
cd subtitle_rendering/subtitle_rendering_service
source venv/bin/activate
export FLASK_RUN_PORT=5004
python src/main.py
```

#### API Gateway:
```bash
cd api_gateway
pip install -r requirements.txt
streamlit run main.py --server.port 8501
```

## API Endpoints

### Video Processing Service (localhost:5001)
- `POST /api/video/upload` - آپلود ویدیو
- `POST /api/video/extract_audio` - استخراج صوت
- `POST /api/video/convert_vertical` - تبدیل به فرمت عمودی
- `POST /api/video/add_background_music` - افزودن موسیقی پس‌زمینه

### Transcription Service (localhost:5002)
- `POST /api/transcription/transcribe` - رونویسی صوت
- `GET /api/transcription/health` - بررسی سلامت سرویس

### Alignment Service (localhost:5003)
- `POST /api/alignment/align` - هم‌ترازی کلمات
- `GET /api/alignment/health` - بررسی سلامت سرویس

### Subtitle Rendering Service (localhost:5004)
- `POST /api/subtitle/render` - رندر زیرنویس
- `GET /api/subtitle/health` - بررسی سلامت سرویس

## مزایای معماری Microservices

1. **مقیاس‌پذیری**: هر سرویس می‌تواند به طور مستقل scale شود
2. **قابلیت نگهداری**: کد هر سرویس جداگانه و قابل نگهداری است
3. **انعطاف‌پذیری**: امکان استفاده از تکنولوژی‌های مختلف برای هر سرویس
4. **مقاومت**: خرابی یک سرویس تأثیر کمتری روی کل سیستم دارد
5. **توسعه موازی**: تیم‌های مختلف می‌توانند روی سرویس‌های مختلف کار کنند

## وابستگی‌ها

- Python 3.11+
- Flask
- Streamlit
- FFmpeg
- Aeneas
- PIL (Pillow)
- Arabic Reshaper
- Requests

## نکات مهم

- تمام سرویس‌ها از CORS پشتیبانی می‌کنند
- فایل‌های موقت در `/tmp` ذخیره می‌شوند
- API Key برای سرویس رونویسی در کد قرار دارد (باید در production تغییر کند)
- برای production باید از load balancer و service discovery استفاده شود

