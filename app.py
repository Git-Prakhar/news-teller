import gradio as gr
from main_classes.Corrector import Corrector
from utils.newsScraper import get_news
from utils.helpers.promptHelper import prompt_generation
from utils.modelrunner import get_model_output
from utils.ttsGenerator import tts_generation
import json

from aiogram import Bot
from aiogram.types import FSInputFile

# Getting Bot Token
with open("keys.json", "r") as f:
    keys = json.load(f)
    TELEGRAM_BOT_TOKEN = keys["TELEGRAM_BOT_TOKEN"]

cr = Corrector()
bot = Bot(TELEGRAM_BOT_TOKEN)


# ----------- UI Update Helpers ----------- #
def update_genre(source):
    if source == "NDTV":
        return gr.update(choices=["Latest News"], value="Latest News")
    else:
        return gr.update(
            choices=[
                "Latest News",
                "Top Latest News",
                "India News",
                "World News",
                "Business News",
                "Sports News",
                "Technology News",
            ],
            value="Latest News",
        )


def update_voice_model(language):
    if language == "English":
        return gr.update(choices=["Kokoro", "Google TTS"], value="Kokoro")
    else:  # Hindi
        return gr.update(choices=["Google TTS"], value="Google TTS")


def update_voice(language, voice_model):
    if voice_model == "Kokoro" and language == "English":
        return gr.update(
            choices=[
                "American Girl (Heart)",
                "Indian Girl (Alpha)",
                "American Male (Fenrir)",
            ],
            value="American Girl (Heart)",
        )
    else:  # Google TTS or Hindi
        return gr.update(choices=["Default"], value="Default")
    
# ----------- Scheduling Logic ----------- #
def schedule_runner(
    model,
    prompt_type,
    source,
    genre,
    language,
    voice_model,
    voice,
    telegram_chat_id,
    scheduled_time_str,
):
    from datetime import datetime
    import threading
    import asyncio
    import time

    try:
        if not scheduled_time_str.strip():
            return "⚠️ Please provide a valid date/time."

        scheduled_time = datetime.strptime(scheduled_time_str, "%Y-%m-%d %H:%M:%S")
        now = datetime.now()
        delay = (scheduled_time - now).total_seconds()

        if delay <= 0:
            return "⚠️ The time must be in the future."

        def wait_and_run():
            try:
                time.sleep(delay)
                asyncio.run(
                    summarize_config(
                        model,
                        prompt_type,
                        source,
                        genre,
                        language,
                        voice_model,
                        voice,
                        telegram_chat_id,
                    )
                )
            except Exception as e:
                print(f"[Scheduler Error] {e}")

        thread = threading.Thread(target=wait_and_run)
        thread.daemon = True
        thread.start()

        return f"📅 Task scheduled for {scheduled_time_str}."
    except ValueError:
        return "❌ Invalid datetime format. Use YYYY-MM-DD HH:MM:SS."


# ----------- Processing Logic ----------- #
async def summarize_config(
    model, prompt_type, source, genre, language, voice_model, voice, telegram_chat_id
):
    try:
        if not telegram_chat_id.strip():
            return "⚠️ Error: Telegram Chat ID cannot be empty."

        if all([model, prompt_type, source, genre, language, voice, telegram_chat_id]):
            await bot.send_message(
                telegram_chat_id, "✅ Configuration received. Processing..."
            )

            model = cr.reverse_correct(model)
            prompt_type = cr.reverse_correct(prompt_type)
            source = cr.reverse_correct(source)
            genre = cr.reverse_correct(genre)
            language = cr.reverse_correct(language)
            voice_model = cr.reverse_correct(voice_model)
            voice = cr.reverse_correct(voice)

            print("Configuration Summary:")
            print(f"Model: {model}")
            print(f"Prompt Type: {prompt_type}")
            print(f"News Source: {source}")
            print(f"Category: {genre}")
            print(f"Language: {language}")
            print(f"Voice Model: {voice_model}")
            print(f"Voice: {voice}")
            print(f"Telegram Chat ID: {telegram_chat_id}")

            # Step 1: Get News
            await bot.send_message(
                telegram_chat_id, f"📰 Getting news from {source}..."
            )
            news_dict = get_news(source, genre)

            # Step 2: Generate Prompt
            await bot.send_message(telegram_chat_id, "💡 Generating prompt...")
            prompt = prompt_generation(news_dict, language, prompt_type)

            # Step 3: Summarize
            await bot.send_message(telegram_chat_id, "✍️ Summarizing news...")
            model_output = get_model_output(prompt, model)

            # Step 4: Generate Audio
            await bot.send_message(telegram_chat_id, "🎤 Generating audio...")
            _, audio_file_path = tts_generation(
                model_output, voice_model, voice, language
            )
            if audio_file_path is not None:
                from nltk.tokenize import word_tokenize

                await bot.send_message(
                    telegram_chat_id,
                    f"🗒️ Summary words: {len(word_tokenize(model_output))}\n📁 Audio file size: {round(audio_file_path.stat().st_size / 1024, 2)} KB",
                )
                await bot.send_message(
                    telegram_chat_id,
                    "📨 Sending audio... please wait a few seconds depending on file size.",
                )

                audio = FSInputFile(path=audio_file_path)
                await bot.send_audio(telegram_chat_id, audio)
                await bot.send_message(
                    telegram_chat_id, "✅ Process completed successfully!"
                )
                return "✅ Process completed successfully! Check your Telegram."

        else:
            return "⚠️ Error: All fields must be filled out."
    except Exception as e:
        return f"❌ An error occurred: {str(e)}"


# ----------- UI ----------- #
with gr.Blocks(theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        "<h1 style='text-align:center'>🤖 News-to-Telegram Bot Configurator</h1>"
    )
    gr.Markdown(
        "Configure your bot, summarize news, and get TTS audio directly in your Telegram."
    )

    with gr.Tab("⚙️ Configuration"):
        with gr.Row():
            with gr.Column():
                gr.Markdown("### Model Settings")
                model = gr.Dropdown(
                    choices=["gemini-2.5-flash", "gemini-2.5-pro"],
                    label="Model",
                    value="gemini-2.5-flash",
                )
                prompt_type = gr.Dropdown(
                    choices=["Simple", "FRIDAY Like Prompt"],
                    label="Prompt Type",
                    value="Simple",
                )

                gr.Markdown("### News Source")
                source = gr.Dropdown(
                    choices=["NDTV", "Times of India"],
                    label="News Source",
                    value="NDTV",
                )
                genre = gr.Dropdown(
                    choices=["Latest"], label="Category", value="Latest"
                )

            with gr.Column():
                gr.Markdown("### Language & Voice")
                language = gr.Dropdown(
                    choices=["English", "Hindi"], label="Language", value="English"
                )
                voice_model = gr.Dropdown(
                    choices=["Kokoro", "Google TTS"],
                    label="Voice Model",
                    value="Kokoro",
                )
                voice = gr.Dropdown(
                    choices=[
                        "American Girl (Heart)",
                        "Indian Girl (Alpha)",
                        "American Male (Fenrir)",
                    ],
                    label="Voice",
                    value="American Girl (Heart)",
                )

                gr.Markdown("### Telegram")
                telegram_chat_id = gr.Textbox(
                    label="Telegram Chat ID",
                    placeholder="Enter your Telegram Chat ID here",
                )

                gr.Markdown("### Schedule (Optional)")
                scheduled_time = gr.Textbox(
                    label="🕒 Schedule Time (YYYY-MM-DD HH:MM:SS)",
                    placeholder="Eg: 2023-12-31 14:30:00",
                )

    with gr.Row():
        submit_btn = gr.Button("🚀 Submit", variant="primary")
        schedule_btn = gr.Button("📅 Schedule", variant="secondary")
        output = gr.Textbox(label="📋 Process Status", interactive=False)

    source.change(update_genre, inputs=source, outputs=genre)
    language.change(update_voice_model, inputs=language, outputs=voice_model)
    language.change(update_voice, inputs=[language, voice_model], outputs=voice)
    voice_model.change(update_voice, inputs=[language, voice_model], outputs=voice)

    submit_btn.click(
        summarize_config,
        inputs=[
            model,
            prompt_type,
            source,
            genre,
            language,
            voice_model,
            voice,
            telegram_chat_id,
        ],
        outputs=output,
    )

    schedule_btn.click(
        schedule_runner,
    inputs=[
        model,
        prompt_type,
        source,
        genre,
        language,
        voice_model,
        voice,
        telegram_chat_id,
        scheduled_time,
    ],
    outputs=output,
)

# ----------- Cleanup on Close ----------- #
async def on_app_close():
    await bot.session.close()

demo.launch()