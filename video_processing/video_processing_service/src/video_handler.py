import os
import uuid
import subprocess
import ffmpeg
from werkzeug.utils import secure_filename

class VideoHandler:
    def __init__(self, temp_dir):
        self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    def save_video(self, uploaded_file):
        """ذخیره فایل ویدیوی آپلود شده"""
        filename = secure_filename(uploaded_file.filename)
        file_ext = os.path.splitext(filename)[1]
        short_name = f"{uuid.uuid4().hex[:8]}{file_ext}"
        videofile_path = os.path.join(self.temp_dir, short_name)
        uploaded_file.save(videofile_path)
        return videofile_path

    def extract_audio(self, videofile_path):
        """استخراج صوت از ویدیو"""
        audiofilename = os.path.join(self.temp_dir, f"{uuid.uuid4().hex[:8]}.mp3")
        ffmpeg_cmd = [
            "ffmpeg", "-y", "-i", videofile_path, "-vn", "-acodec", "mp3", audiofilename
        ]
        try:
            result = subprocess.run(ffmpeg_cmd, check=True, capture_output=True, text=True)
            return audiofilename
        except subprocess.CalledProcessError as e:
            raise Exception(f"خطا در استخراج صوت: {e.stderr}")

    def convert_to_vertical(self, videofile_path):
        """تبدیل ویدیو به فرمت عمودی (1080x1920)"""
        vertical_file = os.path.join(self.temp_dir, f"vertical_{os.path.basename(videofile_path)}")
        ffmpeg_cmd = [
            "ffmpeg", "-y", "-i", videofile_path,
            "-vf", "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(1080-iw)/2:(1920-ih)/2",
            "-c:a", "copy", vertical_file
        ]
        try:
            subprocess.run(ffmpeg_cmd, check=True)
            return vertical_file
        except subprocess.CalledProcessError as e:
            raise Exception(f"خطا در تبدیل به فرمت عمودی: {e.stderr}")

    def get_video_resolution(self, videofile):
        """استخراج رزولوشن ویدیو با استفاده از ffmpeg.probe"""
        probe = ffmpeg.probe(videofile)
        video_info = next((stream for stream in probe['streams'] if stream['codec_type'] == 'video'), None)
        width = int(video_info['width'])
        height = int(video_info['height'])
        return width, height

    def add_background_music(self, video_file, music_file, music_start, music_end, output_file, video_volume=1.0, bgm_volume=0.5):
        """
        استخراج بخش انتخاب‌شده از آهنگ و ترکیب آن به عنوان پس‌زمینه با صدای ویدیو.
        """
        temp_music = os.path.join(self.temp_dir, f"{uuid.uuid4().hex[:8]}_music.mp3")
        extract_cmd = [
            "ffmpeg", "-y", "-ss", str(music_start), "-to", str(music_end),
            "-i", music_file, "-c", "copy", temp_music
        ]
        subprocess.run(extract_cmd, check=True)

        mix_cmd = [
            "ffmpeg", "-y", "-i", video_file, "-i", temp_music,
            "-filter_complex",
            (
                f"[0:a]volume={video_volume}[a0];"
                f"[1:a]volume={bgm_volume}[a1];"
                f"[a1]afade=t=in:ss=0:d=2,afade=t=out:st={max(0, (float(music_end)-float(music_start))-2)}:d=2[a1_faded];"
                f"[a0][a1_faded]amix=inputs=2:duration=first[aout]"
            ),
            "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", output_file
        ]
        subprocess.run(mix_cmd, check=True)
        os.remove(temp_music)
        return output_file

