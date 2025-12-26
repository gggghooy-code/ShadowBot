import io
import os
import requests
import random
import imageio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, CallbackQueryHandler, filters
from deep_translator import GoogleTranslator

# --- كود ضمان عمل FFmpeg على السيرفرات ---
try:
    imageio.plugins.ffmpeg.download()
except:
    pass

# احذف السطر القديم واستخدم هذا فقط
from moviepy import VideoFileClip

# --- الإعدادات ---
# ملاحظة: استبدل التوكن الخاص بك هنا
TELEGRAM_TOKEN = '8570024922:AAGchDIOASs-_f3G-oozAl2_IXnBIE2r3tc'

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📸 Jennifer Lopez", callback_data='Jennifer Lopez')],
        [InlineKeyboardButton("🦸‍♂️ Cristiano Ronaldo", callback_data='Cristiano Ronaldo')],
        [InlineKeyboardButton("🎨 تحويل نص لصورة", callback_data='help_image')],
        [InlineKeyboardButton("🤖 تحدث مع الذكاء الاصطناعي", callback_data='help_chat')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        " [!] SHΔDØW CORE V111 (AI HYBRID) ONLINE.\n"
        "أنا الآن مدعوم بالذكاء الاصطناعي الكامل.\n\n"
        "✨ ماذا يمكنني أن أفعل؟\n"
        "1️⃣ أرسل أي سؤال للدردشة.\n"
        "2️⃣ اطلب 'ارسم كذا' لتوليد صورة.\n"
        "3️⃣ أرسل فيديو لتحويله إلى مقطع صوتي MP3.",
        reply_markup=reply_markup
    )

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """تحويل الفيديو المرسل إلى مقطع صوتي MP3 مع إدارة الذاكرة"""
    message = update.message
    status_msg = await message.reply_text(" [!] جاري استخراج الصوت... قد يستغرق ذلك دقيقة حسب حجم الفيديو.")
    
    video_path = f"video_{message.chat_id}.mp4"
    audio_path = f"audio_{message.chat_id}.mp3"

    try:
        # تحميل الفيديو
        video_file = await message.video.get_file()
        await video_file.download_to_drive(video_path)

        # تحويل الفيديو لصوت (مع تحديد جودة لتقليل استهلاك الرام)
        clip = VideoFileClip(video_path)
        clip.audio.write_audiofile(audio_path, bitrate="128k", verbose=False, logger=None)
        clip.close()

        # إرسال الملف الصوتي
        with open(audio_path, 'rb') as audio:
            await message.reply_audio(audio, caption=" [+] تم تحويل الفيديو بنجاح بواسطة SHΔDØW CORE")
        
        await status_msg.delete()

    except Exception as e:
        await message.reply_text(f" [-] خطأ أثناء التحويل: {str(e)}")
    
    finally:
        # حذف الملفات فوراً لتوفير مساحة السيرفر
        if os.path.exists(video_path): os.remove(video_path)
        if os.path.exists(audio_path): os.remove(audio_path)

async def process_ai_chat(message_obj, text):
    """الدردشة الذكية عبر Pollinations AI"""
    try:
        await message_obj.chat.send_action(action="typing")
        system_prompt = "You are Shadow Core AI, a smart assistant created by Shadow Project."
        chat_url = f"https://text.pollinations.ai/{requests.utils.quote(text)}?system={requests.utils.quote(system_prompt)}"
        
        response = requests.get(chat_url, timeout=30)
        if response.status_code == 200:
            await message_obj.reply_text(f"🤖 {response.text}")
        else:
            await message_obj.reply_text(" [-] محرك الدردشة مشغول حالياً.")
    except Exception as e:
        await message_obj.reply_text(f" [-] خطأ في الدردشة: {str(e)}")

async def process_and_generate_image(message_obj, text):
    """توليد الصور بالذكاء الاصطناعي"""
    status_msg = await message_obj.reply_text(f" [!] جاري تصميم الصورة...")
    try:
        # ترجمة الوصف للإنجليزية لنتائج أفضل
        translated = GoogleTranslator(source='auto', target='en').translate(text)
        clean_prompt = requests.utils.quote(translated)
        seed = random.randint(1, 999999)
        
        image_url = f"https://image.pollinations.ai/prompt/{clean_prompt}?width=1024&height=1024&nologo=true&seed={seed}"
        
        response = requests.get(image_url, timeout=60)
        if response.status_code == 200:
            image_bytes = io.BytesIO(response.content)
            await message_obj.reply_photo(photo=image_bytes, caption=f" [+] تمت المهمة بنجاح!")
            await status_msg.delete()
        else:
            await status_msg.edit_text(" [-] فشل توليد الصورة.")
    except Exception as e:
        await message_obj.reply_text(f" [-] خطأ في التصميم: {str(e)}")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    image_keywords = ['ارسم', 'صورة', 'تخيل', 'draw', 'image', 'picture', 'imagine']
    
    if any(word in user_text.lower() for word in image_keywords):
        await process_and_generate_image(update.message, user_text)
    else:
        await process_ai_chat(update.message, user_text)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == 'help_image':
        await query.message.reply_text("أرسل وصفاً مثل: 'ارسم رائد فضاء في الغابة'")
    elif query.data == 'help_chat':
        await query.message.reply_text("اسألني أي شيء وسأجيبك فوراً.")
    else:
        await process_and_generate_image(query.message, query.data)

if __name__ == '__main__':
    print(" [!] SHΔDØW CORE IS DEPLOYING...")
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.VIDEO, handle_video))
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
    
    application.run_polling()