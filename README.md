# Message Notification Router

This is a rule-based AI router for WhatsApp messages. It takes into account historical interactions, sender trust, group context, and multimodal content (text, image, audio) to classify messages.

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: For audio and image processing, ensure `tesseract-ocr` and `ffmpeg` are installed on your system if not provided by Python libraries alone.*

2. Run the pipeline:
   ```bash
   python code/main.py
   ```

3. Evaluate accuracy against the sample set:
   ```bash
   python code/evaluation/evaluate.py
   ```
