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