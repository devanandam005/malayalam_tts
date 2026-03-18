# Image and Text to Malayalam Speech Conversion System

## 1. Project Overview

**Project Name:** Malayalam Speech Synthesizer  
**Type:** Desktop Application (Python with GUI)  
**Core Functionality:** Converts images or text into Malayalam speech output  
**Target Users:** Visually impaired individuals, Malayalam language learners, accessibility tool users

## 2. Technical Architecture

### Pipeline
```
Image → Image Captioning / OCR → Text → Translation → Malayalam TTS → Audio Output
```

### Components

#### 2.1 Image Processing Module
- **Image Captioning:** BLIP (Bootstrapped Language-Image Pre-training)
  - Model: `Salesforce/blip-image-captioning-base`
  - Generates English descriptions from images
- **OCR:** EasyOCR
  - Supports multiple languages including Malayalam
  - Falls back to image captioning if no text detected

#### 2.2 Translation Module
- **Model:** Helsinki-NLP/opus-mt-ml-en (English to Malayalam)
  - Fine-tuned for Malayalam translation

#### 2.3 Text-to-Speech Module
- **Primary:** gTTS (Google Text-to-Speech)
  - Outputs Malayalam audio
- **Fallback:** pyttsx3 (offline TTS)

## 3. UI/UX Specification

### Layout Structure
- **Single Window Application**
- **Size:** 800x600 pixels (resizable, min 600x500)
- **Layout:** Vertical stack with sections

### Visual Design

#### Color Palette
- **Primary Background:** #1E1E2E (dark blue-gray)
- **Secondary Background:** #313244 (lighter gray)
- **Accent Color:** #89B4FA (soft blue)
- **Text Primary:** #CDD6F4 (light gray)
- **Text Secondary:** #A6ADC8 (muted gray)
- **Success:** #A6E3A1 (soft green)
- **Error:** #F38BA8 (soft red)
- **Button Hover:** #74C7EC (lighter blue)

#### Typography
- **Font Family:** 'Segoe UI', 'Arial', sans-serif
- **Title:** 24px, bold
- **Labels:** 14px, regular
- **Buttons:** 14px, medium

#### Spacing
- **Padding:** 20px (outer), 15px (inner)
- **Element Gap:** 15px
- **Border Radius:** 10px

### Components

#### Header Section
- Title: "Malayalam Speech Synthesizer"
- Subtitle: "Image & Text to Malayalam Audio"
- Language toggle indicator

#### Input Section
- **Image Input Area:**
  - Drag & drop zone (300x200px)
  - Browse button
  - Image preview thumbnail
  - Clear button
- **Text Input Area:**
  - Multi-line text box (placeholder: "Enter text in English...")
  - Character count display
  - Clear button

#### Mode Selector
- Radio buttons: "Image Mode" / "Text Mode"
- Default: Image Mode

#### Control Section
- **Process Button:** Large, prominent
  - Text: "Convert to Malayalam Speech"
  - Disabled state when no input
- **Play/Stop Button:** Appears after processing

#### Output Section
- Status indicator (processing/complete/error)
- Extracted text display (scrollable)
- Malayalam translation display
- Audio playback controls

#### Settings Section
- Voice speed slider (0.5x - 2.0x)
- Save audio checkbox

## 4. Functional Specification

### Core Features

1. **Image Input**
   - Accept formats: JPG, PNG, BMP, WEBP
   - Max file size: 10MB
   - Display preview after selection

2. **Text Input**
   - Accept plain text
   - Max length: 5000 characters
   - Real-time character count

3. **Image Captioning**
   - Use BLIP model for description
   - Display extracted caption
   - Show confidence score if available

4. **OCR**
   - Detect text in images
   - Support Malayalam script recognition
   - Priority: OCR > Captioning for text-heavy images

5. **Translation**
   - English to Malayalam
   - Display both source and translated text

6. **Speech Synthesis**
   - Generate Malayalam audio
   - Adjustable speed
   - Save to file option

### User Interactions
- Drag & drop image onto designated area
- Click to browse for image file
- Type or paste text in input area
- Click process button to start conversion
- Click play button to listen to audio
- Adjust speed slider before processing

### Error Handling
- No image selected: Show prompt message
- No text detected in image: Use captioning fallback
- Translation failure: Display error with option to use original text
- TTS failure: Show error message with retry option
- Network issues: Use offline TTS fallback

## 5. Acceptance Criteria

### Visual Checkpoints
- [ ] Dark theme applied consistently
- [ ] All buttons have hover states
- [ ] Image preview displays correctly
- [ ] Progress indicators work during processing
- [ ] Error messages display in red
- [ ] Success messages display in green

### Functional Checkpoints
- [ ] Can load image via browse button
- [ ] Can load image via drag & drop
- [ ] Image captioning generates description
- [ ] OCR detects text in images
- [ ] Translation produces Malayalam text
- [ ] TTS generates audible speech
- [ ] Audio can be saved to file
- [ ] Speed adjustment works
- [ ] Text input mode works independently
- [ ] Clear buttons reset all fields

### Performance
- Image processing: < 10 seconds
- Translation: < 5 seconds
- TTS generation: < 5 seconds
