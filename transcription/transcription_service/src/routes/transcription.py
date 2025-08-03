import os
from flask import Blueprint, request, jsonify
from src.transcription_handler import TranscriptionService

transcription_bp = Blueprint('transcription', __name__)

# API configuration
API_KEY = "tpsg-FsE20zdGVw0UrzwFKSO4qf5nm1oJoIE"
BASE_URL = "https://api.metisai.ir/openai/v1/audio/transcriptions"

transcription_service = TranscriptionService(API_KEY, BASE_URL)

@transcription_bp.route('/transcribe', methods=['POST'])
def transcribe_audio():
    """رونویسی فایل صوتی"""
    try:
        data = request.get_json()
        audio_path = data.get('audio_path')
        prompt = data.get('prompt', "Please transcribe the attached Persian audio file.")
        
        if not audio_path or not os.path.exists(audio_path):
            return jsonify({'error': 'مسیر فایل صوتی معتبر نیست'}), 400
        
        words_list = transcription_service.transcribe_audio(audio_path, prompt)
        
        return jsonify({
            'success': True,
            'words': words_list,
            'message': 'رونویسی با موفقیت انجام شد'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transcription_bp.route('/health', methods=['GET'])
def health_check():
    """بررسی سلامت سرویس"""
    return jsonify({
        'status': 'healthy',
        'service': 'transcription_service'
    })

