import os
import json
import tempfile
from aeneas.task import Task
from aeneas.executetask import ExecuteTask

class AlignmentService:
    def __init__(self, temp_dir=None):
        if temp_dir is None:
            self.temp_dir = tempfile.gettempdir()
        else:
            self.temp_dir = temp_dir
        os.makedirs(self.temp_dir, exist_ok=True)

    def align_words(self, audio_file, words_list, language="fa"):
        """هم‌ترازی کلمات با استفاده از Aeneas"""
        # ایجاد فایل متن برای aeneas
        transcript_file_path = os.path.join(self.temp_dir, "transcript_for_aeneas.txt")
        with open(transcript_file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(word["word"] for word in words_list))
        
        # ایجاد فایل خروجی JSON
        output_json_file = os.path.join(self.temp_dir, "aeneas_alignment.json")
        
        # تنظیم پیکربندی aeneas
        config_string = f"task_language={language}|os_task_file_format=json|is_text_type=plain"
        task = Task(config_string=config_string)
        task.audio_file_path_absolute = os.path.abspath(audio_file).replace("\\", "/")
        task.text_file_path_absolute = os.path.abspath(transcript_file_path).replace("\\", "/")
        task.sync_map_file_path_absolute = os.path.abspath(output_json_file).replace("\\", "/")
        
        # اجرای تسک
        ExecuteTask(task).execute()
        task.output_sync_map_file()
        
        # خواندن نتیجه
        with open(task.sync_map_file_path_absolute, "r", encoding="utf-8") as f:
            data = json.load(f)
        
        # تبدیل به فرمت مورد نظر
        aligned_words = [
            {"word": frag["lines"][0], "start": float(frag["begin"]), "end": float(frag["end"])}
            for frag in data.get("fragments", []) if frag.get("lines")
        ]
        
        return aligned_words

