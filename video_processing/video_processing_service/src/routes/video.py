import os
import tempfile
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from src.video_handler import VideoHandler

video_bp = Blueprint('video', __name__)

# Initialize video handler with temp directory
TEMP_DIR = os.path.join(tempfile.gettempdir(), 'video_processing')
video_handler = VideoHandler(TEMP_DIR)

@video_bp.route('/upload', methods=['POST'])
def upload_video():
    """آپلود ویدیو و ذخیره آن"""
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'فایل ویدیو یافت نشد'}), 400
        
        video_file = request.files['video']
        if video_file.filename == '':
            return jsonify({'error': 'فایل انتخاب نشده است'}), 400
        
        video_path = video_handler.save_video(video_file)
        
        return jsonify({
            'success': True,
            'video_path': video_path,
            'message': 'ویدیو با موفقیت آپلود شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@video_bp.route('/extract_audio', methods=['POST'])
def extract_audio():
    """استخراج صوت از ویدیو"""
    try:
        data = request.get_json()
        video_path = data.get('video_path')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'مسیر ویدیو معتبر نیست'}), 400
        
        audio_path = video_handler.extract_audio(video_path)
        
        return jsonify({
            'success': True,
            'audio_path': audio_path,
            'message': 'صوت با موفقیت استخراج شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@video_bp.route('/convert_vertical', methods=['POST'])
def convert_vertical():
    """تبدیل ویدیو به فرمت عمودی"""
    try:
        data = request.get_json()
        video_path = data.get('video_path')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'مسیر ویدیو معتبر نیست'}), 400
        
        vertical_path = video_handler.convert_to_vertical(video_path)
        
        return jsonify({
            'success': True,
            'vertical_video_path': vertical_path,
            'message': 'ویدیو به فرمت عمودی تبدیل شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@video_bp.route('/get_resolution', methods=['POST'])
def get_resolution():
    """دریافت رزولوشن ویدیو"""
    try:
        data = request.get_json()
        video_path = data.get('video_path')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'مسیر ویدیو معتبر نیست'}), 400
        
        width, height = video_handler.get_video_resolution(video_path)
        
        return jsonify({
            'success': True,
            'width': width,
            'height': height
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@video_bp.route('/add_background_music', methods=['POST'])
def add_background_music():
    """افزودن موسیقی پس‌زمینه به ویدیو"""
    try:
        data = request.get_json()
        video_path = data.get('video_path')
        music_path = data.get('music_path')
        music_start = data.get('music_start', 0)
        music_end = data.get('music_end', 10)
        video_volume = data.get('video_volume', 1.0)
        bgm_volume = data.get('bgm_volume', 0.5)
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'مسیر ویدیو معتبر نیست'}), 400
        
        if not music_path or not os.path.exists(music_path):
            return jsonify({'error': 'مسیر موسیقی معتبر نیست'}), 400
        
        output_path = os.path.join(TEMP_DIR, f"video_with_music_{os.path.basename(video_path)}")
        result_path = video_handler.add_background_music(
            video_path, music_path, music_start, music_end, 
            output_path, video_volume, bgm_volume
        )
        
        return jsonify({
            'success': True,
            'output_path': result_path,
            'message': 'موسیقی پس‌زمینه با موفقیت اضافه شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

