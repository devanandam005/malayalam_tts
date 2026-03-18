import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinterdnd2 import DND_FILES, TkinterDnD
import threading
import os
import tempfile
from PIL import Image, ImageTk
import numpy as np

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False

try:
    from transformers import BlipProcessor, BlipForConditionalGeneration, AutoModelForSeq2SeqLM, AutoTokenizer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False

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


class MalayalamTTSApp(TkinterDnD.Tk):
    def __init__(self):
        super().__init__()

        self.title("Malayalam Speech Synthesizer")
        self.geometry("800x700")
        self.minsize(600, 600)
        self.configure(bg="#1E1E2E")

        self.current_image_path = None
        self.processed_text = ""
        self.malayalam_text = ""
        self.audio_file = None
        self.tts_engine = None

        if PYTTSX3_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                self.tts_engine.setProperty('rate', 150)
            except:
                self.tts_engine = None

        self.setup_styles()
        self.create_widgets()
        self.apply_styles()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        style.configure('Title.TLabel',
                        background='#1E1E2E',
                        foreground='#CDD6F4',
                        font=('Segoe UI', 24, 'bold'))

        style.configure('Subtitle.TLabel',
                        background='#1E1E2E',
                        foreground='#A6ADC8',
                        font=('Segoe UI', 12))

        style.configure('Custom.TRadiobutton',
                        background='#1E1E2E',
                        foreground='#CDD6F4',
                        font=('Segoe UI', 11))

        style.configure('Section.TLabel',
                        background='#1E1E2E',
                        foreground='#89B4FA',
                        font=('Segoe UI', 14, 'bold'))

        style.configure('Info.TLabel',
                        background='#313244',
                        foreground='#CDD6F4',
                        font=('Segoe UI', 10))

        style.configure('Process.TButton',
                        background='#89B4FA',
                        foreground='#1E1E2E',
                        font=('Segoe UI', 12, 'bold'),
                        borderwidth=0)

        style.map('Process.TButton',
                  background=[('active', '#74C7EC')])

        style.configure('Output.TText',
                        background='#313244',
                        foreground='#CDD6F4',
                        font=('Consolas', 10),
                        borderwidth=0)

    def create_widgets(self):
        main_container = ttk.Frame(self, style='Custom.TFrame')
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        title_label = ttk.Label(main_container, text="Malayalam Speech Synthesizer", style='Title.TLabel')
        title_label.pack(pady=(0, 5))

        subtitle_label = ttk.Label(main_container, text="Image & Text to Malayalam Audio", style='Subtitle.TLabel')
        subtitle_label.pack(pady=(0, 20))

        mode_frame = ttk.Frame(main_container, style='Custom.TFrame')
        mode_frame.pack(fill=tk.X, pady=(0, 15))

        self.mode_var = tk.StringVar(value="image")

        self.image_mode_rb = ttk.Radiobutton(mode_frame, text="Image Mode", variable=self.mode_var,
                                              value="image", style='Custom.TRadiobutton',
                                              command=self.toggle_mode)
        self.image_mode_rb.pack(side=tk.LEFT, padx=10)

        self.text_mode_rb = ttk.Radiobutton(mode_frame, text="Text Mode", variable=self.mode_var,
                                             value="text", style='Custom.TRadiobutton',
                                             command=self.toggle_mode)
        self.text_mode_rb.pack(side=tk.LEFT, padx=10)

        self.input_frame = ttk.LabelFrame(main_container, text="Input", style='Custom.TLabelframe')
        self.input_frame.pack(fill=tk.BOTH, expand=False, pady=(0, 15))

        self.create_image_input()
        self.create_text_input()

        control_frame = ttk.Frame(main_container, style='Custom.TFrame')
        control_frame.pack(fill=tk.X, pady=(0, 15))

        self.process_btn = ttk.Button(control_frame, text="Convert to Malayalam Speech",
                                       style='Process.TButton', command=self.process_input)
        self.process_btn.pack(side=tk.LEFT, padx=5)

        self.play_btn = ttk.Button(control_frame, text="▶ Play Audio",
                                    style='Process.TButton', command=self.play_audio,
                                    state=tk.DISABLED)
        self.play_btn.pack(side=tk.LEFT, padx=5)

        self.save_btn = ttk.Button(control_frame, text="💾 Save Audio",
                                    style='Process.TButton', command=self.save_audio,
                                    state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, padx=5)

        settings_frame = ttk.Frame(main_container, style='Custom.TFrame')
        settings_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(settings_frame, text="Voice Speed:", style='Info.TLabel').pack(side=tk.LEFT, padx=5)

        self.speed_var = tk.DoubleVar(value=1.0)
        self.speed_slider = ttk.Scale(settings_frame, from_=0.5, to=2.0, orient=tk.HORIZONTAL,
                                       variable=self.speed_var, style='Custom.Horizontal.TScale')
        self.speed_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.speed_label = ttk.Label(settings_frame, text="1.0x", style='Info.TLabel')
        self.speed_label.pack(side=tk.LEFT, padx=5)

        self.speed_slider.bind("<Motion>", lambda e: self.speed_label.config(text=f"{self.speed_var.get():.1f}x"))

        output_frame = ttk.LabelFrame(main_container, text="Output", style='Custom.TLabelframe')
        output_frame.pack(fill=tk.BOTH, expand=True)

        self.status_label = ttk.Label(output_frame, text="Ready", style='Info.TLabel')
        self.status_label.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(output_frame, text="Extracted Text:", style='Section.TLabel').pack(anchor=tk.W, padx=10, pady=(10, 5))

        self.extracted_text = tk.Text(output_frame, height=3, style='Output.TText', wrap=tk.WORD)
        self.extracted_text.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(output_frame, text="Malayalam Translation:", style='Section.TLabel').pack(anchor=tk.W, padx=10, pady=(10, 5))

        self.malayalam_text_widget = tk.Text(output_frame, height=3, style='Output.TText', wrap=tk.WORD)
        self.malayalam_text_widget.pack(fill=tk.X, padx=10, pady=5)

        self.progress = ttk.Progressbar(output_frame, mode='indeterminate', style='Custom.Horizontal.TProgressbar')
        self.progress.pack(fill=tk.X, padx=10, pady=10)

    def create_image_input(self):
        self.image_container = ttk.Frame(self.input_frame, style='Custom.TFrame')
        self.image_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.drop_frame = ttk.Frame(self.image_container, style='Drop.TFrame', relief=tk.SUNKEN, borderwidth=2)
        self.drop_frame.pack(fill=tk.BOTH, expand=True)

        self.drop_label = ttk.Label(self.drop_frame, text="Drag & Drop Image Here\nor",
                                     style='Subtitle.TLabel', justify=tk.CENTER)
        self.drop_label.pack(pady=(30, 10))

        self.browse_btn = ttk.Button(self.drop_frame, text="Browse Image",
                                      style='Process.TButton', command=self.browse_image)
        self.browse_btn.pack(pady=10)

        self.drop_frame.drop_target_register(DND_FILES)
        self.drop_frame.dnd_bind('<<Drop>>', self.handle_drop)

        self.image_preview_label = ttk.Label(self.image_container, text="", style='Info.TLabel')
        self.image_preview_label.pack(pady=5)

        self.clear_img_btn = ttk.Button(self.image_container, text="Clear Image",
                                         command=self.clear_image, style='Process.TButton')
        self.clear_img_btn.pack(pady=5)

    def create_text_input(self):
        self.text_container = ttk.Frame(self.input_frame, style='Custom.TFrame')
        self.text_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.text_input = tk.Text(self.text_container, height=6, style='Output.TText', wrap=tk.WORD)
        self.text_input.pack(fill=tk.BOTH, expand=True)

        self.char_count_label = ttk.Label(self.text_container, text="0 / 5000 characters",
                                           style='Info.TLabel')
        self.char_count_label.pack(pady=5)

        self.text_input.bind('<<Modified>>', self.update_char_count)

        clear_text_btn = ttk.Button(self.text_container, text="Clear Text",
                                     command=self.clear_text, style='Process.TButton')
        clear_text_btn.pack(pady=5)

    def apply_styles(self):
        style = ttk.Style()
        style.configure('Custom.TFrame', background='#1E1E2E')
        style.configure('Drop.TFrame', background='#313244')
        style.configure('Custom.TLabelframe', background='#1E1E2E', foreground='#89B4FA')
        style.configure('Custom.TLabelframe.Label', background='#1E1E2E', foreground='#89B4FA', font=('Segoe UI', 11, 'bold'))
        style.configure('Custom.Horizontal.TScale', background='#1E1E2E')
        style.configure('Custom.Horizontal.TProgressbar', background='#89B4FA', troughcolor='#313244')

    def toggle_mode(self):
        mode = self.mode_var.get()
        if mode == "image":
            self.image_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            self.text_container.pack_forget()
        else:
            self.image_container.pack_forget()
            self.text_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def browse_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.webp"), ("All files", "*.*")]
        )
        if file_path:
            self.load_image(file_path)

    def handle_drop(self, event):
        files = self.tk.splitlist(event.data)
        if files:
            file_path = files[0]
            if os.path.isfile(file_path):
                self.load_image(file_path)

    def load_image(self, file_path):
        if os.path.getsize(file_path) > 10 * 1024 * 1024:
            messagebox.showerror("Error", "File size exceeds 10MB limit")
            return

        self.current_image_path = file_path
        try:
            img = Image.open(file_path)
            img.thumbnail((200, 150))
            photo = ImageTk.PhotoImage(img)
            self.image_preview_label.config(image=photo, text="")
            self.image_preview_label.image = photo
        except Exception as e:
            messagebox.showerror("Error", f"Could not load image: {str(e)}")

    def clear_image(self):
        self.current_image_path = None
        self.image_preview_label.config(image="", text="")
        self.image_preview_label.image = None

    def update_char_count(self):
        if self.text_input.edit_modified():
            count = len(self.text_input.get("1.0", tk.END))
            self.char_count_label.config(text=f"{count} / 5000 characters")
            self.text_input.edit_modified(False)

    def clear_text(self):
        self.text_input.delete("1.0", tk.END)
        self.char_count_label.config(text="0 / 5000 characters")

    def process_input(self):
        mode = self.mode_var.get()

        if mode == "image":
            if not self.current_image_path:
                messagebox.showwarning("Warning", "Please select an image first")
                return
        else:
            text = self.text_input.get("1.0", tk.END).strip()
            if not text:
                messagebox.showwarning("Warning", "Please enter some text first")
                return
            if len(text) > 5000:
                messagebox.showwarning("Warning", "Text exceeds 5000 character limit")
                return

        self.process_btn.config(state=tk.DISABLED)
        self.play_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        self.progress.start()

        thread = threading.Thread(target=self.process_in_background, args=(mode,))
        thread.daemon = True
        thread.start()

    def process_in_background(self, mode):
        try:
            if mode == "image":
                extracted = self.extract_text_from_image()
            else:
                extracted = self.text_input.get("1.0", tk.END).strip()

            self.extracted_text.delete("1.0", tk.END)
            self.extracted_text.insert("1.0", extracted)

            malayalam = self.translate_to_malayalam(extracted)
            self.malayalam_text = malayalam

            self.malayalam_text_widget.delete("1.0", tk.END)
            self.malayalam_text_widget.insert("1.0", malayalam)

            self.generate_audio(malayalam)

            self.after(0, self.on_process_complete, True)

        except Exception as e:
            self.after(0, self.on_process_error, str(e))

    def extract_text_from_image(self):
        if not EASYOCR_AVAILABLE and not TRANSFORMERS_AVAILABLE:
            return "OCR and captioning libraries not available. Please install easyocr and transformers."

        text_result = ""

        if EASYOCR_AVAILABLE:
            try:
                reader = easyocr.Reader(['en', 'ml'], gpu=False)
                results = reader.readtext(self.current_image_path)

                detected_text = []
                for bbox, text, prob in results:
                    if text.strip():
                        detected_text.append(text)

                if detected_text:
                    text_result = " ".join(detected_text)
            except Exception as e:
                print(f"OCR Error: {e}")

        if not text_result.strip() and TRANSFORMERS_AVAILABLE:
            try:
                processor = BlipProcessor.from_pretrained("Salesforce/blip-image-captioning-base")
                model = BlipForConditionalGeneration.from_pretrained("Salesforce/blip-image-captioning-base")

                image = Image.open(self.current_image_path).convert('RGB')
                inputs = processor(image, return_tensors="pt")
                out = model.generate(**inputs, max_new_tokens=100)
                text_result = processor.decode(out[0], skip_special_tokens=True)
            except Exception as e:
                print(f"Captioning Error: {e}")
                text_result = "Could not process image"

        return text_result

    def translate_to_malayalam(self, text):
        if not text.strip():
            return ""

        if GOOGLETANS_AVAILABLE:
            try:
                translator = Translator()
                result = translator.translate(text, src='en', dest='ml')
                return result.text
            except Exception as e:
                print(f"Translation Error: {e}")

        return text

    def generate_audio(self, malayalam_text):
        if not malayalam_text.strip():
            return

        speed = self.speed_var.get()

        if GTTS_AVAILABLE:
            try:
                tts = gTTS(text=malayalam_text, lang='ml')
                self.audio_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                tts.save(self.audio_file.name)
                return
            except Exception as e:
                print(f"gTTS Error: {e}")

        if self.tts_engine:
            try:
                self.tts_engine.setProperty('rate', int(150 * speed))
                self.audio_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
                self.tts_engine.save_to_file(malayalam_text, self.audio_file.name)
                self.tts_engine.runAndWait()
                return
            except Exception as e:
                print(f"pyttsx3 Error: {e}")

    def on_process_complete(self, success):
        self.progress.stop()
        self.process_btn.config(state=tk.NORMAL)

        if self.audio_file:
            self.play_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)
            self.status_label.config(text="Processing complete!", foreground='#A6E3A1')
        else:
            self.status_label.config(text="Audio generation failed", foreground='#F38BA8')

    def on_process_error(self, error_msg):
        self.progress.stop()
        self.process_btn.config(state=tk.NORMAL)
        self.status_label.config(text=f"Error: {error_msg}", foreground='#F38BA8')
        messagebox.showerror("Error", f"Processing failed: {error_msg}")

    def play_audio(self):
        if self.audio_file:
            try:
                if os.name == 'nt':
                    os.startfile(self.audio_file.name)
                else:
                    import subprocess
                    subprocess.call(['xdg-open', self.audio_file.name])
            except Exception as e:
                messagebox.showerror("Error", f"Could not play audio: {str(e)}")

    def save_audio(self):
        if self.audio_file:
            save_path = filedialog.asksaveasfilename(
                title="Save Audio",
                defaultextension=".mp3",
                filetypes=[("MP3 files", "*.mp3"), ("All files", "*.*")]
            )
            if save_path:
                try:
                    import shutil
                    shutil.copy(self.audio_file.name, save_path)
                    messagebox.showinfo("Success", f"Audio saved to {save_path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Could not save audio: {str(e)}")

    def on_closing(self):
        if self.audio_file and os.path.exists(self.audio_file.name):
            try:
                os.unlink(self.audio_file.name)
            except:
                pass
        if self.tts_engine:
            try:
                self.tts_engine.stop()
            except:
                pass
        self.destroy()


if __name__ == "__main__":
    app = MalayalamTTSApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
