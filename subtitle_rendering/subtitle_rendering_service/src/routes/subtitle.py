import os
import tempfile
from flask import Blueprint, request, jsonify
from src.subtitle_renderer import SubtitleRenderer

subtitle_bp = Blueprint('subtitle', __name__)

# Initialize subtitle renderer with temp directory
TEMP_DIR = os.path.join(tempfile.gettempdir(), 'subtitle_rendering')
subtitle_renderer = SubtitleRenderer(TEMP_DIR)

@subtitle_bp.route('/render', methods=['POST'])
def render_subtitles():
    """رندر کردن زیرنویس روی ویدیو"""
    try:
        data = request.get_json()
        video_path = data.get('video_path')
        words = data.get('words', [])
        font_path = data.get('font_path', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')
        font_size = data.get('font_size', 40)
        subtitle_y_offset = data.get('subtitle_y_offset', 50)
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'مسیر ویدیو معتبر نیست'}), 400
        
        if not words:
            return jsonify({'error': 'لیست کلمات خالی است'}), 400
        
        # ایجاد نام فایل خروجی
        output_filename = os.path.join(TEMP_DIR, f"subtitled_{os.path.basename(video_path)}")
        
        result_path = subtitle_renderer.add_subtitles(
            video_path, words, font_path, font_size, output_filename, subtitle_y_offset
        )
        
        return jsonify({
            'success': True,
            'output_path': result_path,
            'message': 'زیرنویس با موفقیت اضافه شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@subtitle_bp.route('/health', methods=['GET'])
def health_check():
    """بررسی سلامت سرویس"""
    return jsonify({
        'status': 'healthy',
        'service': 'subtitle_rendering_service'
    })

