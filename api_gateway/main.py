import os
import uuid
import json
import requests
import tempfile
import streamlit as st

# Configuration for microservices
VIDEO_SERVICE_URL = "http://localhost:5001"
TRANSCRIPTION_SERVICE_URL = "http://localhost:5002"
ALIGNMENT_SERVICE_URL = "http://localhost:5003"
SUBTITLE_SERVICE_URL = "http://localhost:5004"

class MicroservicesClient:
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        os.makedirs(self.temp_dir, exist_ok=True)

    def upload_video(self, uploaded_file):
        """آپلود ویدیو به سرویس پردازش ویدیو"""
        files = {'video': uploaded_file}
        response = requests.post(f"{VIDEO_SERVICE_URL}/api/video/upload", files=files)
        return response.json()

    def extract_audio(self, video_path):
        """استخراج صوت از ویدیو"""
        data = {'video_path': video_path}
        response = requests.post(f"{VIDEO_SERVICE_URL}/api/video/extract_audio", json=data)
        return response.json()

    def convert_to_vertical(self, video_path):
        """تبدیل ویدیو به فرمت عمودی"""
        data = {'video_path': video_path}
        response = requests.post(f"{VIDEO_SERVICE_URL}/api/video/convert_vertical", json=data)
        return response.json()

    def transcribe_audio(self, audio_path, prompt="Please transcribe the attached Persian audio file."):
        """رونویسی صوت"""
        data = {'audio_path': audio_path, 'prompt': prompt}
        response = requests.post(f"{TRANSCRIPTION_SERVICE_URL}/api/transcription/transcribe", json=data)
        return response.json()

    def align_words(self, audio_path, words, language="fa"):
        """هم‌ترازی کلمات"""
        data = {'audio_path': audio_path, 'words': words, 'language': language}
        response = requests.post(f"{ALIGNMENT_SERVICE_URL}/api/alignment/align", json=data)
        return response.json()

    def render_subtitles(self, video_path, words, font_path=None, font_size=40, subtitle_y_offset=50):
        """رندر کردن زیرنویس"""
        data = {
            'video_path': video_path,
            'words': words,
            'font_size': font_size,
            'subtitle_y_offset': subtitle_y_offset
        }
        if font_path:
            data['font_path'] = font_path
        response = requests.post(f"{SUBTITLE_SERVICE_URL}/api/subtitle/render", json=data)
        return response.json()

    def add_background_music(self, video_path, music_path, music_start, music_end, video_volume=1.0, bgm_volume=0.5):
        """افزودن موسیقی پس‌زمینه"""
        data = {
            'video_path': video_path,
            'music_path': music_path,
            'music_start': music_start,
            'music_end': music_end,
            'video_volume': video_volume,
            'bgm_volume': bgm_volume
        }
        response = requests.post(f"{VIDEO_SERVICE_URL}/api/video/add_background_music", json=data)
        return response.json()

def main():
    st.title("سیستم تولید زیرنویس ویدیو - معماری Microservices")
    
    client = MicroservicesClient()
    
    # Initialize session state
    for key in ['video_path', 'audio_path', 'words', 'output_path']:
        if key not in st.session_state:
            st.session_state[key] = None
    
    # File upload
    video_file = st.file_uploader("ویدیو را انتخاب کنید", type=["mp4", "avi", "mov"])
    
    # Video format selection
    video_format = st.radio("انتخاب فرمت ویدئو:", ("ویدیو اصلی", "اینستا/یوتیوب (عمودی)"))
    
    # Language selection
    language = st.selectbox("انتخاب زبان زیرنویس", ["فارسی", "English"])
    
    # Subtitle settings
    use_subtitles = st.checkbox("تولید زیرنویس", value=True)
    subtitle_y_offset = st.slider("موقعیت عمودی زیرنویس (پیکسل از پایین)", min_value=0, max_value=200, value=50)
    
    # Background music settings
    use_background_music = st.checkbox("استفاده از آهنگ پس‌زمینه", value=False)
    music_path = None
    if use_background_music:
        background_music_file = st.file_uploader("فایل آهنگ پس‌زمینه را انتخاب کنید", type=["mp3", "wav"])
        if background_music_file is not None:
            music_path = os.path.join(client.temp_dir, f"{uuid.uuid4().hex[:8]}_bgmusic.mp3")
            with open(music_path, "wb") as f:
                f.write(background_music_file.read())
            
            music_range = st.slider("انتخاب محدوده زمانی آهنگ (ثانیه)",
                                    min_value=0.0, max_value=60.0,
                                    value=(0.0, 10.0), step=0.1)
            bgm_volume = st.slider("تنظیم حجم آهنگ پس‌زمینه", min_value=0.0, max_value=1.0, value=0.5, step=0.01)
            video_volume = st.slider("تنظیم حجم صدای ویدیو", min_value=0.0, max_value=1.0, value=1.0, step=0.01)
        else:
            use_background_music = False
    
    # Process button
    if st.button("تولید ویدئو") and video_file:
        try:
            # Step 1: Upload video
            with st.spinner('آپلود ویدیو...'):
                upload_result = client.upload_video(video_file)
                if not upload_result.get('success'):
                    st.error(f"خطا در آپلود ویدیو: {upload_result.get('error')}")
                    return
                st.session_state.video_path = upload_result['video_path']
                st.success('ویدیو با موفقیت آپلود شد')
            
            # Step 2: Convert to vertical if needed
            if video_format == "اینستا/یوتیوب (عمودی)":
                with st.spinner('تبدیل به فرمت عمودی...'):
                    convert_result = client.convert_to_vertical(st.session_state.video_path)
                    if not convert_result.get('success'):
                        st.error(f"خطا در تبدیل فرمت: {convert_result.get('error')}")
                        return
                    st.session_state.video_path = convert_result['vertical_video_path']
                    st.success('ویدیو به فرمت عمودی تبدیل شد')
            
            # Display video
            st.write("ویدیو:")
            st.video(st.session_state.video_path)
            
            if use_subtitles:
                # Step 3: Extract audio
                with st.spinner('استخراج صوت از ویدیو...'):
                    audio_result = client.extract_audio(st.session_state.video_path)
                    if not audio_result.get('success'):
                        st.error(f"خطا در استخراج صوت: {audio_result.get('error')}")
                        return
                    st.session_state.audio_path = audio_result['audio_path']
                    st.success('فایل صوتی ایجاد شد')
                
                # Step 4: Transcribe audio
                with st.spinner('دریافت زیرنویس از API...'):
                    transcription_result = client.transcribe_audio(st.session_state.audio_path)
                    if not transcription_result.get('success'):
                        st.error(f"خطا در رونویسی: {transcription_result.get('error')}")
                        return
                    words_list = transcription_result['words']
                
                # Allow editing of transcription
                words_list_str = st.text_area("ویرایش JSON زیرنویس (اختیاری):",
                                             json.dumps(words_list, ensure_ascii=False, indent=4))
                words_list = json.loads(words_list_str) if words_list_str.strip().lower() != "null" else []
                
                # Step 5: Align words
                aeneas_lang = "fa" if language == "فارسی" else "eng"
                with st.spinner('هم‌ترازی کلمات...'):
                    alignment_result = client.align_words(st.session_state.audio_path, words_list, aeneas_lang)
                    if not alignment_result.get('success'):
                        st.error(f"خطا در هم‌ترازی: {alignment_result.get('error')}")
                        return
                    st.session_state.words = alignment_result['aligned_words']
                    st.success('هم‌ترازی کلمات انجام شد')
                
                # Step 6: Render subtitles
                font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
                font_size = 40
                
                with st.spinner('ساخت ویدیوی زیرنویس‌دار...'):
                    subtitle_result = client.render_subtitles(
                        st.session_state.video_path, st.session_state.words, 
                        font_path, font_size, subtitle_y_offset
                    )
                    if not subtitle_result.get('success'):
                        st.error(f"خطا در رندر زیرنویس: {subtitle_result.get('error')}")
                        return
                    st.session_state.output_path = subtitle_result['output_path']
                    st.success('زیرنویس با موفقیت اضافه شد')
            else:
                st.session_state.output_path = st.session_state.video_path
            
            # Step 7: Add background music if requested
            final_output = st.session_state.output_path
            if use_background_music and music_path is not None:
                start_time, end_time = music_range
                with st.spinner('افزودن آهنگ پس‌زمینه به ویدیو...'):
                    music_result = client.add_background_music(
                        st.session_state.output_path, music_path, start_time, end_time,
                        video_volume, bgm_volume
                    )
                    if not music_result.get('success'):
                        st.error(f"خطا در افزودن موسیقی: {music_result.get('error')}")
                        return
                    final_output = music_result['output_path']
                    st.success('موسیقی پس‌زمینه اضافه شد')
            
            # Display final result
            if final_output:
                st.write("ویدیوی نهایی:")
                st.video(final_output)
                st.success('پردازش کامل شد!')
        
        except Exception as e:
            st.error(f"خطایی رخ داده است: {e}")

if __name__ == "__main__":
    main()

