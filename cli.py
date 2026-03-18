"""
Simple CLI version of Malayalam TTS - works with basic dependencies
"""
import argparse
import os
import tempfile

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    import pyttsx3
    PYTTSX3_AVAILABLE = True
except ImportError:
    PYTTSX3_AVAILABLE = False

try:
    from googletrans import Translator
    GOOGLETANS_AVAILABLE = True
except ImportError:
    GOOGLETANS_AVAILABLE = False


def translate_to_malayalam(text):
    if not GOOGLETANS_AVAILABLE:
        print("Warning: googletrans not available. Using original text.")
        return text
    
    try:
        translator = Translator()
        result = translator.translate(text, src='en', dest='ml')
        return result.text
    except Exception as e:
        print(f"Translation error: {e}")
        return text


def text_to_speech(text, output_file=None, speed=1.0):
    if not GTTS_AVAILABLE and not PYTTSX3_AVAILABLE:
        print("Error: No TTS engine available. Install gtts or pyttsx3.")
        return None
    
    if output_file is None:
        output_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3').name
    
    if GTTS_AVAILABLE:
        try:
            tts = gTTS(text=text, lang='ml')
            tts.save(output_file)
            print(f"Audio saved to: {output_file}")
            return output_file
        except Exception as e:
            print(f"gTTS error: {e}")
    
    if PYTTSX3_AVAILABLE:
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', int(150 * speed))
            engine.save_to_file(text, output_file)
            engine.runAndWait()
            print(f"Audio saved to: {output_file}")
            return output_file
        except Exception as e:
            print(f"pyttsx3 error: {e}")
    
    return None


def play_audio(file_path):
    if os.name == 'nt':
        os.startfile(file_path)
    else:
        import subprocess
        subprocess.call(['xdg-open', file_path])


def main():
    parser = argparse.ArgumentParser(description='Convert text to Malayalam speech')
    parser.add_argument('text', nargs='*', help='Text to convert (or use -i flag for input file)')
    parser.add_argument('-i', '--input-file', type=str, help='Input text file')
    parser.add_argument('-o', '--output', type=str, help='Output audio file')
    parser.add_argument('-s', '--speed', type=float, default=1.0, help='Speech speed (0.5-2.0)')
    parser.add_argument('-p', '--play', action='store_true', help='Play audio after generation')
    parser.add_argument('-t', '--translate', action='store_true', default=True, help='Translate to Malayalam')
    
    args = parser.parse_args()
    
    # Get text input
    if args.input_file:
        with open(args.input_file, 'r', encoding='utf-8') as f:
            text = f.read()
    elif args.text:
        text = ' '.join(args.text)
    else:
        text = input("Enter text to convert: ")
    
    print(f"Input text: {text}")
    
    # Translate
    if args.translate:
        print("Translating to Malayalam...")
        malayalam_text = translate_to_malayalam(text)
        print(f"Malayalam: {malayalam_text}")
    else:
        malayalam_text = text
    
    # Generate speech
    print("Generating speech...")
    audio_file = text_to_speech(malayalam_text, args.output, args.speed)
    
    if audio_file and args.play:
        print("Playing audio...")
        play_audio(audio_file)


if __name__ == "__main__":
    main()
