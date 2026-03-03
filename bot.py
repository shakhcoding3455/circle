import asyncio
import os
import logging
import tempfile
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, BufferedInputFile
from aiogram.filters import CommandStart
from moviepy import VideoFileClip


BOT_TOKEN = "8720652558:AAEt-qfrUu_rKe8tbUERT8FyXfae93qZr04"

MAX_VIDEO_NOTE_DURATION = 60

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


async def download_file(file_id: str, dest_path: str):
    file = await bot.get_file(file_id)
    await bot.download_file(file.file_path, destination=dest_path)
@dp.message(F.video_note)
async def video_note_to_video(message: Message):
    status = await message.answer("⏳ Yumaloq videoni oddiy videoga aylantiryapman...")

    with tempfile.TemporaryDirectory() as tmpdir:
        input_path = os.path.join(tmpdir, "input.mp4")
        output_path = os.path.join(tmpdir, "output.mp4")

        try:
            await download_file(message.video_note.file_id, input_path)

            clip = VideoFileClip(input_path)
            clip.write_videofile(output_path, codec="libx264", audio_codec="aac", logger=None)
            clip.close()

            with open(output_path, "rb") as f:
                video_data = f.read()

            await message.answer_video(
                video=BufferedInputFile(video_data, filename="video.mp4"),
                caption="✅ Mana oddiy video!"
            )
            await status.delete()

        except Exception as e:
            logger.error(f"Xato: {e}")
            await status.edit_text(f"❌ Xato: {e}")

@dp.message(F.video)
async def video_to_video_note(message: Message):
    video = message.video
    duration = video.duration

    if duration > MAX_VIDEO_NOTE_DURATION:
        await message.answer(
            f"⚠️ Video {duration} soniya. Telegram {MAX_VIDEO_NOTE_DURATION} soniya cheklov qo'yadi.\n"
            f"Faqat birinchi {MAX_VIDEO_NOTE_DURATION} soniyasi olinadi."
        )

    status = await message.answer("⏳ Oddiy videoni yumaloq videoga aylantiryapman...")

    with tempfile.TemporaryDirectory() as tmpdir:
        input_path = os.path.join(tmpdir, "input.mp4")
        output_path = os.path.join(tmpdir, "output.mp4")

        try:
            await download_file(video.file_id, input_path)

            clip = VideoFileClip(input_path)
            if clip.duration > MAX_VIDEO_NOTE_DURATION:
                clip = clip.subclipped(0, MAX_VIDEO_NOTE_DURATION)
            w, h = clip.size
            min_side = min(w, h)
            x1 = (w - min_side) // 2
            y1 = (h - min_side) // 2
            x2 = x1 + min_side
            y2 = y1 + min_side

            clip = clip.cropped(x1=x1, y1=y1, x2=x2, y2=y2)  # moviepy 2.x
            clip = clip.resized((384, 384))                    # moviepy 2.x

            clip.write_videofile(output_path, codec="libx264", audio_codec="aac", logger=None)
            clip.close()

            actual_duration = min(duration, MAX_VIDEO_NOTE_DURATION)

            with open(output_path, "rb") as f:
                video_data = f.read()

            await message.answer_video_note(
                video_note=BufferedInputFile(video_data, filename="note.mp4"),
                duration=actual_duration,
                length=384
            )
            await status.delete()

        except Exception as e:
            logger.error(f"Xato: {e}")
            await status.edit_text(f"❌ Xato: {e}")


@dp.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "👋 Salom! Men Video Konvertor botman.\n\n"
        "🔵 Yumaloq video yuborsang → oddiy videoga aylantirib beraman\n"
        "📹 Oddiy video yuborsang → yumaloq videoga aylantirib beraman\n\n"
        "Eslatma: Telegram yumaloq videolarga 60 soniya cheklov qo'yadi."
    )


async def main():
    logger.info("Bot ishga tushmoqda...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())