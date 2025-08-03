import os
import uuid
import subprocess
import arabic_reshaper
from PIL import Image, ImageDraw, ImageFont

def group_words_into_triplets(words):
    """تقسیم‌بندی کلمات به گروه‌های سه کلمه‌ای"""
    groups = []
    for i in range(0, len(words), 3):
        groups.append(words[i:i + 3])
    return groups

class SubtitleRenderer:
    def __init__(self, temp_dir):
        self.temp_dir = temp_dir
        self.bitmap_subs_dir = os.path.join(temp_dir, "bitmapsubs")
        os.makedirs(self.bitmap_subs_dir, exist_ok=True)

    def _render_karaoke_video_for_sentence(self, sentence, font, fontsize, sentence_index):
        """تولید ویدیو کارائوکه برای یک جمله با پس‌زمینه RGB (128, 10, 12) و گوشه‌های گرد"""
        sentence_text = " ".join([w["word"] for w in sentence])
        reshaped_text = arabic_reshaper.reshape(sentence_text)
        font_obj = ImageFont.truetype(font, fontsize)
        dummy = Image.new("RGBA", (1, 1))
        draw_dummy = ImageDraw.Draw(dummy)
        bbox = draw_dummy.textbbox((0, 0), reshaped_text, font=font_obj)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        y_offset = 30
        padding_x = 60  # پدینگ افقی برای کشیده‌تر شدن مستطیل
        img_width = text_width + padding_x * 2
        img_height = text_height + y_offset + 10
        if img_width % 2 != 0:
            img_width += 1
        if img_height % 2 != 0:
            img_height += 1

        # ایجاد تصویر پس‌زمینه شفاف
        background = Image.new("RGBA", (img_width, img_height), (0, 0, 0, 0))

        # رسم مستطیل با گوشه‌های گرد و رنگ (128, 10, 12, 255)
        draw_bg = ImageDraw.Draw(background)
        corner_radius = 20  # شعاع گردی گوشه‌ها برای جمع‌تر شدن
        draw_bg.rounded_rectangle(
            [(10, 10), (img_width - 10, img_height - 10)],
            radius=corner_radius,
            fill=(128, 10, 12, 255)
        )

        # ایجاد تصویر پایه (متن سفید)
        base_img = Image.new("RGBA", (img_width, img_height), (0, 0, 0, 0))
        draw_base = ImageDraw.Draw(base_img)
        draw_base.text((padding_x, y_offset), reshaped_text, font=font_obj, fill=(255, 255, 255, 255), anchor="lt")

        # ایجاد تصویر هایلایت (متن سبز)
        highlight_img = Image.new("RGBA", (img_width, img_height), (0, 0, 0, 0))
        draw_highlight = ImageDraw.Draw(highlight_img)
        draw_highlight.text((padding_x, y_offset), reshaped_text, font=font_obj, fill=(0, 255, 0, 255), anchor="lt")

        # ترکیب پس‌زمینه با متن پایه
        frame_base = Image.alpha_composite(background, base_img)

        sentence_start = sentence[0]["start"]
        sentence_end = sentence[-1]["end"]
        sentence_duration = sentence_end - sentence_start
        fps = 10
        total_frames = max(int(sentence_duration * fps), 10)
        frames_dir = os.path.join(self.bitmap_subs_dir, f"karaoke_{sentence_index}")
        os.makedirs(frames_dir, exist_ok=True)

        for frame in range(total_frames):
            current_time = sentence_start + (frame / fps)
            frame_img = frame_base.copy()
            highlighted_words = [w for w in sentence if current_time >= w["start"]]
            if highlighted_words:
                partial_text = " ".join([w["word"] for w in highlighted_words])
                reshaped_partial = arabic_reshaper.reshape(partial_text)
                highlight_width = draw_dummy.textlength(reshaped_partial, font=font_obj)
                left = int(padding_x + text_width - highlight_width)
                top = int(y_offset)
                right = int(padding_x + text_width)
                bottom = int(y_offset + text_height)
                crop_box = (left, top, right, bottom)
                highlight_part = highlight_img.crop(crop_box)
                frame_img.paste(highlight_part, (left, top), highlight_part)

            frame_path = os.path.join(frames_dir, f"frame_{frame:04d}.png")
            frame_img.save(frame_path, "PNG")

        input_pattern = os.path.join(frames_dir, "frame_%04d.png")
        video_path = os.path.join(self.bitmap_subs_dir, f"karaoke_{sentence_index}.mov")
        ffmpeg_cmd = [
            "ffmpeg", "-y", "-framerate", str(fps), "-i", input_pattern,
            "-t", str(sentence_duration), "-c:v", "qtrle", "-pix_fmt", "argb", video_path
        ]
        subprocess.run(ffmpeg_cmd, check=True)
        return video_path, sentence_start, sentence_end, img_width, img_height

    def add_subtitles(self, videofile, words, font, fontsize, output_filename, subtitle_y_offset=50):
        """
        اضافه کردن زیرنویس به ویدیو با استفاده از offset تنظیم‌پذیر.
        در این نسخه، کلمات به گروه‌های سه کلمه‌ای تقسیم می‌شوند.
        """
        triplet_groups = group_words_into_triplets(words)
        overlay_items = []
        for i, group in enumerate(triplet_groups):
            if not group or group[-1]["end"] <= group[0]["start"]:
                continue
            try:
                vid_path, start, end, overlay_w, overlay_h = self._render_karaoke_video_for_sentence(
                    group, font, fontsize, i
                )
                overlay_items.append({"video": vid_path, "start": start, "end": end, "w": overlay_w, "h": overlay_h})
            except Exception as ex:
                raise Exception(f"خطا در تولید ویدئوی کارائوکه برای گروه {i}: {ex}")
        
        if not overlay_items:
            # اگر هیچ overlay ایجاد نشده، فقط ویدیو را کپی کن
            subprocess.run(["ffmpeg", "-y", "-i", videofile, "-c", "copy", output_filename], check=True)
            return output_filename
        
        ffmpeg_cmd = ["ffmpeg", "-y", "-i", videofile]
        for item in overlay_items:
            ffmpeg_cmd += ["-itsoffset", str(item["start"]), "-i", item["video"]]
        filter_complex = "[0:v]format=rgba[base];"
        for idx, item in enumerate(overlay_items):
            filter_complex += (
                f"[base][{idx + 1}:v]overlay=x=(main_w-{item['w']})/2:"
                f"y=main_h-{item['h']}-{subtitle_y_offset}:"
                f"enable='between(t,{item['start']},{item['end']})'[base];"
            )
        filter_complex += "[base]copy[vidout]"
        ffmpeg_cmd += [
            "-filter_complex", filter_complex, "-map", "[vidout]", "-map", "0:a?",
            "-c:v", "libx264", "-c:a", "aac", "-pix_fmt", "yuv420p", output_filename
        ]
        subprocess.run(ffmpeg_cmd, check=True)
        return output_filename

