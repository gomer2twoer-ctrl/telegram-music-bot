import os
import yt_dlp
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Telegram токен беремо з Environment Variable
TOKEN = os.environ.get("7442169158:AAHaFf_ovf9mnlqSAX9rrqMiUUnTIJXuGWM")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привіт! Надішли мені назву пісні або посилання, і я завантажу її для тебе."
    )

def download_music(query: str) -> str:
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'outtmpl': 'music/%(title)s.%(ext)s',
    }

    if not query.startswith("http"):
        query = f"ytsearch:{query}"

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(query, download=True)
        filename = ydl.prepare_filename(result)
        mp3_filename = filename.rsplit('.', 1)[0] + '.mp3'
        return mp3_filename

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    try:
        music_file = download_music(user_text)
        if os.path.exists(music_file):
            with open(music_file, 'rb') as audio:
                await update.message.reply_audio(audio)
            os.remove(music_file)
        else:
            await update.message.reply_text(f"Файл не знайдено: {music_file}")
    except Exception as e:
        await update.message.reply_text(f"Сталася помилка: {e}")

def main():
    # Створюємо застосунок
    application = Application.builder().token(TOKEN).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.run_polling()

if __name__ == "__main__":
    # Переконайся, що існує папка music
    os.makedirs("music", exist_ok=True)
    main()
