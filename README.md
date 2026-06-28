# AI Voice Notes Transcriber and Assistant

## Objective
This project converts voice notes into text, summarizes the spoken content,
and lets the user chat with the transcript to ask questions about it.

## Problem Statement
Voice notes are widely used for meetings, lectures, and personal reminders.
Finding important information inside long recordings is difficult. This app
turns audio into structured, searchable, and interactive text.

## Tech Stack
- **Flask** – backend logic
- **Gradio** – frontend / UI
- **Groq API** – Whisper model (speech-to-text) + Llama model (summarization & chat)

## Architecture Flow
```
User Audio -> Gradio UI -> Flask Backend -> Whisper (Speech-to-Text)
                                                  |
                                            Transcript (text)
                                                  |
                                     Groq LLM (Summary + Chat Answers)
```

## Features
1. **Audio Input** – Upload or record a voice note directly in the browser.
2. **Speech-to-Text** – Converts the audio into a full text transcript using Groq's Whisper model.
3. **Summarization** – Generates a short bullet-point summary of the transcript.
4. **Chat with Transcript** – Users can ask questions and get answers based only on the transcript content.

## How to Run
1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Get a free Groq API key from https://console.groq.com/keys
3. Set your API key as an environment variable:
   ```
   export GROQ_API_KEY="your_key_here"
   ```
4. Run the app:
   ```
   python app_github.py
   ```
5. Open the local URL shown in the terminal (usually http://127.0.0.1:7860)

## Demo Flow
1. Upload/record a short voice note.
2. Click "Transcribe & Summarize".
3. View the transcript and summary.
4. Type a question in the chat box and click "Ask" to get answers based on the recording.

## Future Improvements (Bonus Features)
- Keyword extraction
- Download transcript as TXT
- Multi-language support
- Action item extraction
- Slack/Telegram notifications when a new transcript is ready
