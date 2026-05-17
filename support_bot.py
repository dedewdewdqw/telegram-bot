"""
Support Bot — Mijoz ↔ Admin
============================
Mijoz botga yozadi → Admin ko'radi
Admin reply qiladi → Mijozga yetadi
"""

import logging
from telegram import Update
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters,
)

# ===================== SOZLAMALAR =====================

BOT_TOKEN = "8800408169:AAHdc9Y0Cjr2sh8G83cQG_TjoneAkrxO0OU"
ADMIN_ID = 7488882252

# ===================== LOGGING =====================

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ===================== MIJOZDAN XABAR =====================

async def mijozdan_xabar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mijoz yozsa — adminga yuboradi"""
    user = update.effective_user
    msg = update.message

    # Adminmi? Unda bu funksiya ishlamaydi
    if user.id == ADMIN_ID:
        return

    # Mijoz ismini olish
    ism = user.full_name or "Noma'lum"
    username = f"@{user.username}" if user.username else "username yo'q"

    # Adminga xabar yuborish
    # Matn xabar
    if msg.text:
        await context.bot.send_message(
            chat_id=ADMIN_ID,
            text=(
                f"👤 *{ism}* ({username})\n"
                f"🆔 `{user.id}`\n\n"
                f"💬 {msg.text}"
            ),
            parse_mode="Markdown"
        )

    # Rasm
    elif msg.photo:
        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=msg.photo[-1].file_id,
            caption=(
                f"👤 *{ism}* ({username})\n"
                f"🆔 `{user.id}`\n\n"
                f"🖼 Rasm yubordi"
                + (f"\n📝 {msg.caption}" if msg.caption else "")
            ),
            parse_mode="Markdown"
        )

    # Video
    elif msg.video:
        await context.bot.send_video(
            chat_id=ADMIN_ID,
            video=msg.video.file_id,
            caption=(
                f"👤 *{ism}* ({username})\n"
                f"🆔 `{user.id}`\n\n"
                f"🎥 Video yubordi"
            ),
            parse_mode="Markdown"
        )

    # Fayl
    elif msg.document:
        await context.bot.send_document(
            chat_id=ADMIN_ID,
            document=msg.document.file_id,
            caption=(
                f"👤 *{ism}* ({username})\n"
                f"🆔 `{user.id}`\n\n"
                f"📎 Fayl yubordi"
            ),
            parse_mode="Markdown"
        )

    # Ovozli xabar
    elif msg.voice:
        await context.bot.send_voice(
            chat_id=ADMIN_ID,
            voice=msg.voice.file_id,
            caption=(
                f"👤 *{ism}* ({username})\n"
                f"🆔 `{user.id}`"
            ),
            parse_mode="Markdown"
        )

    # Mijozga tasdiqlash
    await update.message.reply_text(
        "✅ Xabaringiz qabul qilindi! Tez orada javob beramiz."
    )


# ===================== ADMINDEN JAVOB =====================

async def adminden_javob(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Admin reply qilsa — mijozga yuboradi"""
    user = update.effective_user
    msg = update.message

    # Faqat admin uchun
    if user.id != ADMIN_ID:
        return

    # Reply qilingan xabardagi mijoz ID sini topish
    if not msg.reply_to_message:
        await update.message.reply_text(
            "⚠️ Mijozga javob berish uchun uning xabarini *Reply* qiling!",
            parse_mode="Markdown"
        )
        return

    # Mijoz ID ni xabardan olish
    asl_xabar = msg.reply_to_message.text or msg.reply_to_message.caption or ""
    
    mijoz_id = None
    for qator in asl_xabar.split("\n"):
        if "🆔" in qator:
            # ID ni ajratib olish
            qismlar = qator.replace("🆔", "").replace("`", "").strip()
            try:
                mijoz_id = int(qismlar)
            except:
                pass
            break

    if not mijoz_id:
        await update.message.reply_text(
            "⚠️ Mijoz ID topilmadi. Iltimos, to'g'ri xabarni Reply qiling."
        )
        return

    # Mijozga xabar yuborish
    try:
        if msg.text:
            await context.bot.send_message(
                chat_id=mijoz_id,
                text=f"💬 {msg.text}"
            )
        elif msg.photo:
            await context.bot.send_photo(
                chat_id=mijoz_id,
                photo=msg.photo[-1].file_id,
                caption=msg.caption or ""
            )
        elif msg.video:
            await context.bot.send_video(
                chat_id=mijoz_id,
                video=msg.video.file_id,
                caption=msg.caption or ""
            )
        elif msg.document:
            await context.bot.send_document(
                chat_id=mijoz_id,
                document=msg.document.file_id,
                caption=msg.caption or ""
            )
        elif msg.voice:
            await context.bot.send_voice(
                chat_id=mijoz_id,
                voice=msg.voice.file_id
            )

        await update.message.reply_text("✅ Javob mijozga yuborildi!")

    except Exception as e:
        await update.message.reply_text(f"❌ Xato: {e}")


# ===================== ASOSIY =====================

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Admin xabarlari (reply) — birinchi
    app.add_handler(MessageHandler(
        filters.Chat(ADMIN_ID) & ~filters.COMMAND,
        adminden_javob
    ))

    # Mijoz xabarlari — ikkinchi
    app.add_handler(MessageHandler(
        ~filters.Chat(ADMIN_ID) & ~filters.COMMAND,
        mijozdan_xabar
    ))

    print("🤖 Support bot ishga tushdi!")
    print(f"👤 Admin ID: {ADMIN_ID}")
    app.run_polling()


if __name__ == "__main__":
    main()
