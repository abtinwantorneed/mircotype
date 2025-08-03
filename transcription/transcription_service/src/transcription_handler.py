import requests
import json

class TranscriptionService:
    def __init__(self, api_key, base_url):
        self.api_key = api_key
        self.base_url = base_url

    def transcribe_audio(self, audiofilename, prompt="Please transcribe the attached Persian audio file."):
        """رونویسی صوت با استفاده از API"""
        headers = {"Authorization": f"Bearer {self.api_key}"}
        with open(audiofilename, "rb") as f:
            files = {"file": f}
            data = {
                "model": "whisper-1",
                "response_format": "verbose_json",
                "word_timestamps": True,
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "You are a high-accuracy Persian transcriber using the Whisper API. Your task is to precisely convert the input audio file into Persian text. Please follow these guidelines:\n\n"
                            "1. Accurately transcribe all Persian words with correct spelling and proper punctuation, including appropriate spacing.\n"
                            "2. Minimize spelling errors and mistakes caused by local pronunciations.\n"
                            "3. In cases of ambiguity in any word or sentence, use the closest correct form.\n"
                            "4. When both Persian and English words are present, transcribe the English words in English and the Persian words in Persian.\n"
                            "5. Only support Persian and English languages.\n"
                            "6. The audio files are typically in MP3 or WAV formats and the quality is generally good.\n\n"
                            "The goal of this transcription is to produce text that is flawless in terms of spelling and punctuation, making it suitable for official use and publication."
                        ),
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            response = requests.post(self.base_url, headers=headers, files=files, data=data)

        if response.status_code == 200:
            transcription_result = response.json()
            words_list = []
            max_gap = 1.0
            if "segments" in transcription_result:
                for seg in transcription_result["segments"]:
                    if seg.get("words"):
                        seg_words = seg["words"]
                    else:
                        segment_text = seg.get("text", "")
                        seg_start = seg.get("start", 0)
                        seg_end = seg.get("end", 0)
                        splitted = segment_text.split()
                        duration_per_word = (seg_end - seg_start) / len(splitted) if splitted else 0
                        seg_words = [
                            {"word": w, "start": round(seg_start + i * duration_per_word, 2),
                             "end": round(seg_start + (i + 1) * duration_per_word, 2)}
                            for i, w in enumerate(splitted)
                        ]
                    for idx, w in enumerate(seg_words):
                        if idx > 0 and w["start"] - seg_words[idx - 1]["end"] > max_gap:
                            w["start"] = seg_words[idx - 1]["end"] + 0.1
                        words_list.append(w)
            else:
                words_list = transcription_result.get("words", [])
            return words_list
        else:
            raise Exception(f"خطا در API: {response.status_code} - {response.text}")

