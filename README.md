# Malayalam Speech Synthesizer

An accessibility tool that converts images and text to Malayalam speech.

## Features

- **Image Mode**: Extract text from images using OCR or generate captions
- **Text Mode**: Convert English text to Malayalam speech
- **Adjustable Speed**: Control speech speed (0.5x - 2.0x)
- **Save Audio**: Export audio as MP3 files

## Installation

### 1. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 2. Install Optional ML Libraries

For full functionality (OCR + Image Captioning):

```bash
pip install easyocr transformers torch
```

### 3. Run the Application

```bash
python main.py
```

## Usage

### GUI Application

1. Launch `main.py`
2. Choose mode: **Image Mode** or **Text Mode**
3. **Image Mode**: 
   - Drag & drop an image or click "Browse Image"
   - Click "Convert to Malayalam Speech"
4. **Text Mode**:
   - Enter English text in the text box
   - Click "Convert to Malayalam Speech"
5. Use playback controls to listen or save audio

### CLI Usage

```bash
# Simple text to speech
python cli.py "Hello world"

# From file
python cli.py -i input.txt -o output.mp3

# With auto-play
python cli.py "Welcome" -p
```

## Requirements

### Minimum (Basic TTS)
- Python 3.8+
- gtts or pyttsx3
- googletrans

### Full Features
- easyocr (OCR)
- transformers (Image captioning)
- torch (ML framework)
- tkinterdnd2 (Drag & drop)

## Project Structure

```
malayalam_tts/
├── main.py          # GUI Application
├── cli.py           # CLI Application  
├── requirements.txt # Dependencies
├── SPEC.md          # Specification
└── README.md        # This file
```

## Pipeline

```
Image → [OCR/Captioning] → Text → [Translation] → Malayalam Text → [TTS] → Audio
```

## License

MIT License
