"""
AI VOICE NOTES TRANSCRIBER AND ASSISTANT
------------------------------------------
What this app does (in simple words):
1. User uploads/records a voice note (audio file)
2. We send that audio to Groq's Whisper model -> it converts speech to TEXT
3. We send that TEXT to Groq's AI model -> it gives us a SUMMARY
4. User can ask questions about the transcript -> AI answers using the transcript as context

We use:
- Flask  -> handles the backend logic (talking to Groq API)
- Gradio -> gives us a ready-made web interface (no need to write HTML/CSS)
- Groq API -> does BOTH speech-to-text (Whisper) AND the AI chat/summary
"""

import os
import gradio as gr
import requests
from groq import Groq

# -----------------------------
# STEP 1: Connect to Groq API
# -----------------------------
# Put your Groq API key here, OR set it as an environment variable called GROQ_API_KEY
# Get a free key from: https://console.groq.com/keys
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "PASTE_YOUR_GROQ_API_KEY_HERE")

client = Groq(api_key=GROQ_API_KEY)

# Make.com webhook URL - sends transcript + summary to Google Sheets
MAKE_WEBHOOK_URL = "PASTE_YOUR_MAKE_WEBHOOK_URL_HERE"

# This variable will store the transcript so the chat feature can use it later
current_transcript = ""


# ----------------------------------------
# STEP 2: Function to convert audio -> text
# ----------------------------------------
def transcribe_audio(audio_file):
    """
    Takes an audio file (from Gradio mic/upload) and sends it to Groq's
    Whisper model. Whisper listens to the audio and types out what was said.
    """
    global current_transcript

    if audio_file is None:
        return "Please upload or record an audio file first.", ""

    # Open the audio file in 'read binary' mode and send it to Groq
    with open(audio_file, "rb") as file:
        transcription = client.audio.transcriptions.create(
            file=file,
            model="whisper-large-v3",  # Groq's speech-to-text model
        )

    current_transcript = transcription.text

    # After transcribing, also generate a summary right away
    summary = summarize_text(current_transcript)

    # Send the transcript and summary to Make.com (which saves it to Google Sheets)
    try:
        requests.post(MAKE_WEBHOOK_URL, json={"transcript": current_transcript, "summary": summary})
    except Exception as e:
        print("Webhook error:", e)

    return current_transcript, summary


# ----------------------------------------
# STEP 3: Function to summarize the text
# ----------------------------------------
def summarize_text(transcript):
    """
    Takes the transcript text and asks Groq's AI model (Llama) to
    write a short, clear summary of it.
    """
    if not transcript:
        return "No transcript available to summarize."

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that summarizes voice note transcripts clearly and concisely.",
            },
            {
                "role": "user",
                "content": f"Summarize this transcript in 3-5 short bullet points:\n\n{transcript}",
            },
        ],
    )

    return response.choices[0].message.content


# ----------------------------------------
# STEP 4: Function to chat with the transcript
# ----------------------------------------
def chat_with_transcript(question, history):
    """
    Takes a user's question and answers it using the transcript as context.
    'history' is the chat history shown in the Gradio Chatbot UI.
    """
    global current_transcript

    if not current_transcript:
        history.append((question, "Please upload and transcribe an audio file first."))
        return history, ""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful assistant. Answer the user's question ONLY "
                    "based on the transcript provided below. If the answer is not "
                    "in the transcript, say so.\n\nTRANSCRIPT:\n" + current_transcript
                ),
            },
            {"role": "user", "content": question},
        ],
    )

    answer = response.choices[0].message.content
    history.append((question, answer))
    return history, ""


# ----------------------------------------
# STEP 5: Build the Gradio interface (the UI / website)
# ----------------------------------------
with gr.Blocks(title="AI Voice Notes Transcriber and Assistant") as demo:
    gr.Markdown("# 🎙️ AI Voice Notes Transcriber and Assistant")
    gr.Markdown("Upload or record a voice note. Get the transcript, a summary, and chat about it!")

    with gr.Row():
        audio_input = gr.Audio(sources=["upload", "microphone"], type="filepath", label="Upload or Record Voice Note")
        transcribe_btn = gr.Button("Transcribe & Summarize", variant="primary")

    with gr.Row():
        transcript_output = gr.Textbox(label="Transcript", lines=8)
        summary_output = gr.Textbox(label="Summary", lines=8)

    gr.Markdown("## 💬 Chat with your Transcript")
    chatbot = gr.Chatbot(label="Ask questions about the voice note")
    question_input = gr.Textbox(label="Ask a question", placeholder="e.g. What was the main topic discussed?")
    ask_btn = gr.Button("Ask")

    # Connect buttons to functions
    transcribe_btn.click(
        fn=transcribe_audio,
        inputs=audio_input,
        outputs=[transcript_output, summary_output],
    )

    ask_btn.click(
        fn=chat_with_transcript,
        inputs=[question_input, chatbot],
        outputs=[chatbot, question_input],
    )

# ----------------------------------------
# STEP 6: Run the app
# ----------------------------------------
if __name__ == "__main__":
    demo.launch()
