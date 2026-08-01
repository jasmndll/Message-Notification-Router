import os
import pandas as pd
import tempfile

try:
    import pytesseract
    from PIL import Image
    HAS_TESSERACT = True
except ImportError:
    pytesseract = None
    Image = None
    HAS_TESSERACT = False

try:
    import speech_recognition as sr
    from pydub import AudioSegment
    HAS_AUDIO = True
except ImportError:
    sr = None
    AudioSegment = None
    HAS_AUDIO = False

class MediaProcessor:
    def __init__(self):
        self.recognizer = sr.Recognizer() if HAS_AUDIO else None

    def process_media(self, context):
        """
        Given the message context, extracts text from media and updates the context.
        """
        media_text = ""
        media_path = context.get('media_path')
        media_type = context['message'].get('media_type')
        
        if not media_path or pd.isna(media_type):
            context['media_text'] = media_text
            return context
            
        if media_type == 'image':
            media_text = self.extract_image_text(media_path)
        elif media_type == 'voice':
            media_text = self.extract_audio_text(media_path)
            
        context['media_text'] = media_text
        return context

    def extract_image_text(self, image_path):
        if not HAS_TESSERACT or not os.path.exists(image_path):
            return ""
        try:
            image = Image.open(image_path)
            return pytesseract.image_to_string(image).strip()
        except Exception as e:
            return ""

    def extract_audio_text(self, audio_path):
        if not HAS_AUDIO or not os.path.exists(audio_path):
            return ""
        try:
            # Convert to wav
            audio = AudioSegment.from_file(audio_path)
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
                audio.export(tmp.name, format="wav")
                tmp_path = tmp.name
            
            with sr.AudioFile(tmp_path) as source:
                audio_data = self.recognizer.record(source)
                text = self.recognizer.recognize_sphinx(audio_data)
                
            os.remove(tmp_path)
            return text.strip()
        except Exception as e:
            return ""
