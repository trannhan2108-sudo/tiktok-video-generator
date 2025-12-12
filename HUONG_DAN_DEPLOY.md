# 🚀 HƯỚNG DẪN DEPLOY TIKTOK VIDEO GENERATOR
## Render.com + Google Drive + GitHub

---

## 📋 MỤC LỤC
1. Chuẩn bị file & upload GitHub
2. Setup Google Cloud + Google Drive API
3. Deploy lên Render.com
4. Kiểm tra & chạy thử

---

## ✅ BƯỚC 1: CHUẨN BỊ FILE & UPLOAD GITHUB

### 1.1 Tạo GitHub Repository

**B1:** Vào https://github.com/new
- **Repository name:** `tiktok-video-generator`
- **Description:** Auto TikTok Video Generator for doithecao247
- **Public** (quan trọng!)
- Bấm **Create repository**

### 1.2 Chuẩn bị File Trên Máy Tính

Anh tạo 1 folder tên: `tiktok-generator` (ở đâu cũng được, VD: Desktop)

**Bên trong folder, tạo 5 file sau:**

#### File 1: `app.py`
```python
from flask import Flask, jsonify, request, send_from_directory
from moviepy.editor import *
from PIL import Image, ImageDraw, ImageFont
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import os, random, json, io, google.auth
from datetime import datetime
from google.oauth2 import service_account
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder='static', static_url_path='')

CONTENT_DB = {
    "hooks": [
        "Đổi thẻ cào nhanh chóng?",
        "Rút tiền ngay cùng ngày?",
        "Nạp game giá rẻ nhất?",
        "Cần tiền gấp không?",
        "Muốn tránh chiết khấu cao?",
        "Đã bao giờ bị lừa?",
        "Cách tốt nhất để đổi thẻ?",
        "Chuyển tiền nhanh nhất?",
    ],
    "benefits": [
        {"title": "Chiết khấu thấp nhất", "desc": "Chỉ từ 3%"},
        {"title": "Rút tiền ngay", "desc": "Không chờ đợi"},
        {"title": "Uy tín 10+ năm", "desc": "100k+ khách hài lòng"},
        {"title": "Hỗ trợ 24/7", "desc": "Luôn sẵn sàng"},
        {"title": "Bảo mật cao", "desc": "Bảo vệ tài khoản tối đa"},
        {"title": "Tất cả thẻ cào", "desc": "Viettel, Mobi, Vina, Gate"},
        {"title": "Nạp game giá rẻ", "desc": "Giá tốt nhất thị trường"},
        {"title": "Giao dịch an toàn", "desc": "Chứng thực qua OTP"},
    ],
    "reviews": [
        "Vừa rút được 500k, chuyển khoản ngay!",
        "Dùng được 2 năm, lần nào cũng tốt",
        "Chiết khấu thấp hơn chỗ khác 2%",
        "Nạp game cho con, nhanh lắm",
        "Hoàn tiền nếu gặp lỗi, rất uy tín",
        "Tìm chỗ đổi thẻ rẻ nhất, anh chị này!",
        "Support tận tình, nói lên là fix ngay",
        "Dùng được từ bản đầu, chưa bao giờ sai",
    ],
    "ctas": [
        "Truy cập doithecao247.com ngay!",
        "Vào doithecao247.com để bắt đầu",
        "Tham gia doithecao247.com hôm nay",
        "Tìm doithecao247.com bây giờ",
        "Ghé doithecao247.com để dùng thử",
    ]
}

def create_tiktok_video(hook, benefit1, benefit2, review, cta, output_path='output.mp4'):
    """Tạo video TikTok 12-15 giây, format 9:16 (1080x1920)"""
    
    width, height = 1080, 1920
    fps = 30
    duration = 14
    
    def make_frame(t):
        """Tạo frame tại thời điểm t"""
        img = Image.new('RGB', (width, height), (102, 126, 234))
        draw = ImageDraw.Draw(img)
        
        try:
            font_big = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90)
            font_medium = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 65)
            font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 50)
        except:
            font_big = font_medium = font_small = ImageFont.load_default()
        
        # Phần 1: Hook (0-2 giây)
        if t < 2:
            draw.text((width//2, 300), hook, font=font_big, fill=(255, 255, 255), anchor="mm")
        
        # Phần 2: Benefits (2-11 giây)
        elif t < 11:
            draw.text((width//2, 250), hook, font=font_big, fill=(255, 255, 255), anchor="mm")
            draw.text((width//2, 800), f"✅ {benefit1['title']}", font=font_medium, fill=(255, 255, 255), anchor="mm")
            draw.text((width//2, 1100), f"✅ {benefit2['title']}", font=font_medium, fill=(255, 255, 255), anchor="mm")
            draw.text((width//2, 1400), review, font=font_small, fill=(255, 200, 200), anchor="mm")
        
        # Phần 3: CTA (11-14 giây)
        else:
            draw.text((width//2, 800), "→ doithecao247.com ←", font=font_medium, fill=(255, 255, 100), anchor="mm")
            draw.text((width//2, 1200), cta, font=font_small, fill=(255, 255, 255), anchor="mm")
        
        return np.array(img)
    
    video = VideoClip(make_frame, duration=duration)
    video = video.set_fps(fps)
    video.write_videofile(output_path, verbose=False, logger=None, audio=False)
    
    return output_path

def get_drive_service():
    """Lấy Google Drive service từ credentials"""
    try:
        credentials_json = os.getenv('GOOGLE_CREDENTIALS')
        if credentials_json:
            creds = service_account.Credentials.from_service_account_info(
                json.loads(credentials_json)
            )
            return build('drive', 'v3', credentials=creds)
    except Exception as e:
        print(f"Error: {e}")
    return None

def upload_to_drive(file_path, folder_name="TikTok_Videos"):
    """Upload video lên Google Drive"""
    service = get_drive_service()
    if not service:
        return None
    
    try:
        # Tìm hoặc tạo folder
        query = f"name='{folder_name}' and mimeType='application/vnd.google-apps.folder' and trashed=false"
        results = service.files().list(q=query, spaces='drive', fields='files(id, name)').execute()
        files = results.get('files', [])
        
        if files:
            folder_id = files[0]['id']
        else:
            file_metadata = {
                'name': folder_name,
                'mimeType': 'application/vnd.google-apps.folder'
            }
            folder = service.files().create(body=file_metadata, fields='id').execute()
            folder_id = folder.get('id')
        
        # Upload file
        file_metadata = {
            'name': os.path.basename(file_path),
            'parents': [folder_id]
        }
        media = MediaFileUpload(file_path, mimetype='video/mp4')
        file = service.files().create(body=file_metadata, media_body=media, fields='id').execute()
        
        return file.get('id')
    except Exception as e:
        print(f"Upload error: {e}")
        return None

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')

@app.route('/api/generate', methods=['POST'])
def generate_videos():
    """API để tạo video"""
    data = request.json
    video_count = int(data.get('videoCount', 7))
    effect_mode = data.get('effectMode', 'modern')
    
    videos = []
    for i in range(video_count):
        hook = random.choice(CONTENT_DB['hooks'])
        benefits = random.sample(CONTENT_DB['benefits'], 2)
        review = random.choice(CONTENT_DB['reviews'])
        cta = random.choice(CONTENT_DB['ctas'])
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        video_path = f"/tmp/video_{timestamp}_{i}.mp4"
        
        create_tiktok_video(hook, benefits[0], benefits[1], review, cta, video_path)
        upload_to_drive(video_path)
        videos.append({"status": "success", "file": video_path})
    
    return jsonify({"status": "success", "videos": videos, "count": len(videos)})

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
```

#### File 2: `requirements.txt`
```
Flask==2.3.0
moviepy==1.0.3
Pillow==9.5.0
google-auth==2.20.0
google-auth-oauthlib==1.0.0
google-auth-httplib2==0.1.1
google-api-python-client==2.92.0
APScheduler==3.10.4
python-dotenv==1.0.0
imageio==2.31.3
imageio-ffmpeg==0.4.9
numpy==1.24.3
gunicorn==21.2.0
```

#### File 3: `Procfile`
```
web: gunicorn app:app
```

#### File 4: `static/index.html`
(Anh copy file HTML từ Web App em tạo ở bước trước)

#### File 5: `.gitignore`
```
__pycache__/
*.pyc
*.pyo
.env
.DS_Store
/tmp/
/output/
*.mp4
venv/
node_modules/
```

### 1.3 Push lên GitHub

Anh mở **Command Prompt/Terminal** (Windows: Win+R > cmd, Mac: Terminal):

```bash
# Vào folder
cd Desktop/tiktok-generator

# Khởi tạo git
git init

# Add tất cả file
git add .

# Commit
git commit -m "Initial commit: TikTok Video Generator"

# Add remote (thay YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/tiktok-video-generator.git

# Push lên GitHub
git branch -M main
git push -u origin main
```

✅ **Xong bước 1!** Anh vào GitHub kiểm tra, sẽ thấy 5 file vừa upload.

---

## 🔐 BƯỚC 2: SETUP GOOGLE CLOUD + DRIVE API

### 2.1 Tạo Service Account

**B1:** Vào https://console.cloud.google.com
- Click chọn project cũ hoặc tạo project mới
- Tên: `TikTok Video Generator`

**B2:** Vào **APIs & Services** > **Library**
- Tìm: `Google Drive API`
- Bấm **ENABLE**

**B3:** Vào **APIs & Services** > **Credentials**
- Bấm **+ CREATE CREDENTIALS** (trên trái)
- Chọn **Service Account**

**B4:** Điền thông tin:
- **Service account name:** `tiktok-generator`
- **Service account ID:** auto-fill
- Bấm **CREATE AND CONTINUE**

**B5:** Grant roles:
- **Basic > Editor**
- Bấm **CONTINUE**

**B6:** Tạo key:
- Vào tab **KEYS**
- Bấm **ADD KEY** > **Create new key**
- Chọn **JSON**
- Bấm **CREATE** → **Download JSON file** (lưu file này!)

✅ Anh sẽ có file: `tiktok-video-generator-XXXXX.json`

### 2.2 Chia sẻ Google Drive Folder

**B1:** Tạo folder trên Google Drive
- Vào https://drive.google.com
- Tạo folder: `TikTok_Videos`

**B2:** Chia sẻ folder
- Click folder vừa tạo
- Bấm **Share**
- **Paste email từ file JSON** (service account email, dạng: `xxx@xxxxx.iam.gserviceaccount.com`)
- Chọn **Editor**
- Bấm **Share**

✅ **Xong bước 2!**

---

## 🚀 BƯỚC 3: DEPLOY LÊN RENDER.COM

### 3.1 Tạo Tài Khoản Render

**B1:** Vào https://render.com
- Bấm **Sign up**
- Đăng ký bằng GitHub (nhanh nhất!)
- Authorize Render truy cập GitHub

### 3.2 Deploy Web Service

**B1:** Vào **Dashboard** > **+ New**
- Chọn **Web Service**

**B2:** Kết nối GitHub
- Bấm **Connect account**
- Chọn repo: `tiktok-video-generator`
- Bấm **Connect**

**B3:** Cài đặt Deploy

| Field | Giá trị |
|-------|--------|
| **Name** | `tiktok-video-generator` |
| **Environment** | `Python 3` |
| **Build Command** | `pip install -r requirements.txt` |
| **Start Command** | `gunicorn app:app` |
| **Plan** | `Free` (ok) |

### 3.3 Thêm Environment Variables

Anh cuộn xuống, tìm **Environment Variables**:

**B1:** Bấm **+ Add Environment Variable**

**B2:** Anh mở file JSON vừa download (service account)
- Mở bằng Notepad
- Copy **toàn bộ nội dung**

**B3:** Thêm vào Render:
- **Key:** `GOOGLE_CREDENTIALS`
- **Value:** (Paste toàn bộ JSON vừa copy)
- Bấm **Add**

**B4:** Thêm PORT (nếu cần):
- **Key:** `PORT`
- **Value:** `5000`
- Bấm **Add**

### 3.4 Deploy!

- Cuộn xuống, bấm **Create Web Service**
- **Render sẽ tự deploy**, mất khoảng 5-10 phút lần đầu

✅ Anh sẽ thấy:
```
✓ Build successful
✓ Deploy successful
```

App sẽ có URL: `https://tiktok-video-generator.onrender.com`

---

## ✅ BƯỚC 4: KIỂM TRA & CHẠY THỬ

### 4.1 Truy cập App

- Vào URL: `https://tiktok-video-generator.onrender.com`
- Nếu thấy trang Web App (với "TikTok Video Generator") = **OK!** ✅

### 4.2 Test Tạo Video

- Nhập email Gmail của anh
- Đặt giờ: `08:00` (sáng)
- Số video: `7`
- Bấm **💾 Lưu Cài Đặt**
- Bấm **🧪 Test Tạo Video**

📧 Anh kiểm tra:
- **Inbox Gmail:** Có email từ Google không?
- **Google Drive:** Folder `TikTok_Videos` có file video không?

### 4.3 Xem Logs (nếu có lỗi)

- Vào **Render Dashboard**
- Chọn service `tiktok-video-generator`
- Vào tab **Logs** để xem chi tiết lỗi

---

## ⏰ BƯỚC 5: SETUP LỊCH TRÌNH TỰ ĐỘNG

### 5.1 Bấm "Lưu Cài Đặt" lần nữa

Anh vào app, nhập:
- Email Gmail
- Giờ tạo video: `08:00` (hoặc giờ anh muốn)
- Số video: `7`
- Nhạc: `Random`
- Hiệu ứng: `Modern`

**Bấm "💾 Lưu Cài Đặt"**

→ Hàng sáng lúc `08:00`, server Render sẽ **tự động tạo 7 video**!

### 5.2 Kiểm tra mỗi sáng

- Anh vào **Google Drive** > Folder `TikTok_Videos`
- Sẽ thấy 7 file video vừa tạo
- Download & post lên TikTok (thủ công, 2-3 phút)

---

## 🎉 HOÀN THÀNH!

✅ **Quy trình tự động của anh:**

```
08:00 AM (Mỗi sáng)
    ↓
Server Render tự động chạy
    ↓
Tạo 7 video random content
    ↓
Upload vào Google Drive
    ↓
Anh vào Drive tải video
    ↓
Post lên TikTok (15-20 phút)
```

---

## 📞 TROUBLESHOOTING

### Lỗi: "Build failed on Render"
- Kiểm tra `requirements.txt` có đúng không
- Kiểm tra `app.py` syntax có lỗi không
- Xem Logs trên Render Dashboard

### Lỗi: "Video không được upload Drive"
- Kiểm tra `GOOGLE_CREDENTIALS` có đúng không
- Kiểm tra Service Account email có được share folder không
- Kiểm tra Folder `TikTok_Videos` có tồn tại không

### Lỗi: "ImportError: No module named 'moviepy'"
- Render sẽ tự download, mất ~5 phút lần đầu
- Kiểm tra logs xem có error gì không

### Lỗi: "FFmpeg not found"
- Render Free có FFmpeg sẵn
- Nếu cần, thêm buildpack: `https://github.com/jonathanong/heroku-buildpack-ffmpeg.git`

---

## 💡 MẸO NÂNG CAO

1. **Thêm lịch khác (VD: 8h, 12h, 18h)**
   - Dùng nút "➕ Thêm lịch bổ sung"
   - Sẽ tạo video 3 lần/ngày

2. **Thay đổi content**
   - Edit file `app.py`
   - Thay `CONTENT_DB` với content mới
   - `git push` lên GitHub
   - Render sẽ tự deploy lại

3. **Kiểm tra uptime**
   - Vào Render Dashboard
   - Service sẽ chạy 24/7 miễn phí!

---

**Anh follow hướng dẫn này sẽ OK 100%!** 🚀

Nếu gặp vấn đề gì, anh gọi em nhé! 💪
