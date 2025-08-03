import os
from flask import Blueprint, request, jsonify
from src.alignment_handler import AlignmentService

alignment_bp = Blueprint('alignment', __name__)

alignment_service = AlignmentService()

@alignment_bp.route('/align', methods=['POST'])
def align_words():
    """هم‌ترازی کلمات با فایل صوتی"""
    try:
        data = request.get_json()
        audio_path = data.get('audio_path')
        words_list = data.get('words', [])
        language = data.get('language', 'fa')
        
        if not audio_path or not os.path.exists(audio_path):
            return jsonify({'error': 'مسیر فایل صوتی معتبر نیست'}), 400
        
        if not words_list:
            return jsonify({'error': 'لیست کلمات خالی است'}), 400
        
        aligned_words = alignment_service.align_words(audio_path, words_list, language)
        
        return jsonify({
            'success': True,
            'aligned_words': aligned_words,
            'message': 'هم‌ترازی کلمات با موفقیت انجام شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alignment_bp.route('/health', methods=['GET'])
def health_check():
    """بررسی سلامت سرویس"""
    return jsonify({
        'status': 'healthy',
        'service': 'alignment_service'
    })

