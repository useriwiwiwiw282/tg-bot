"""
Telegram Proxy Bot — пересылает сообщения владельцу.
Установка: pip install pyTelegramBotAPI
Запуск:    python bot.py
"""

import telebot
from telebot import types

# ──────────────────────────────────────────────
# НАСТРОЙКИ — заполни перед запуском
# ──────────────────────────────────────────────
BOT_TOKEN   = "ВАШ_ТОКЕН_БОТА"   # получить у @BotFather
OWNER_ID    = 123456789           # твой Telegram user ID (узнать у @userinfobot)
# ──────────────────────────────────────────────

bot = telebot.TeleBot(BOT_TOKEN)

# ── /start ────────────────────────────────────
@bot.message_handler(commands=["start"])
def cmd_start(msg: types.Message):
    name = msg.from_user.first_name or "Привет"
    bot.send_message(
        msg.chat.id,
        f"👋 {name}!\n\n"
        "Напиши своё сообщение — я передам его владельцу.\n"
        "Можно отправить текст, фото, видео или голосовое.",
    )

# ── Входящие сообщения от пользователей ───────
@bot.message_handler(
    content_types=["text", "photo", "video", "audio",
                   "voice", "document", "sticker"]
)
def forward_to_owner(msg: types.Message):
    user = msg.from_user
    uid  = user.id
    name = f"{user.first_name or ''} {user.last_name or ''}".strip()
    username = f"@{user.username}" if user.username else "нет username"

    header = (
        f"📩 Новое сообщение\n"
        f"👤 {name} ({username})\n"
        f"🆔 {uid}\n"
        "─────────────────"
    )

    # Пересылаем заголовок
    bot.send_message(OWNER_ID, header)

    # Пересылаем само сообщение (сохраняет тип: фото, голос и т.д.)
    bot.forward_message(OWNER_ID, msg.chat.id, msg.message_id)

    # Кнопка «Ответить»
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton(
            "↩️ Ответить",
            callback_data=f"reply:{uid}:{name}"
        )
    )
    bot.send_message(OWNER_ID, "Хочешь ответить?", reply_markup=markup)

    # Подтверждение отправителю
    bot.send_message(uid, "✅ Сообщение отправлено! Ожидай ответа.")


# ── Владелец нажал «Ответить» ─────────────────
@bot.callback_query_handler(func=lambda c: c.data.startswith("reply:"))
def ask_reply(call: types.CallbackQuery):
    _, uid, name = call.data.split(":", 2)
    bot.answer_callback_query(call.id)
    msg = bot.send_message(
        OWNER_ID,
        f"✏️ Напиши ответ для **{name}** (следующим сообщением):",
        parse_mode="Markdown",
    )
    bot.register_next_step_handler(msg, send_reply, int(uid), name)


def send_reply(msg: types.Message, uid: int, name: str):
    """Отправляет ответ владельца пользователю."""
    try:
        bot.send_message(uid, f"✉️ Ответ:\n\n{msg.text}")
        bot.send_message(OWNER_ID, f"✅ Ответ отправлен пользователю {name}.")
    except Exception as e:
        bot.send_message(OWNER_ID, f"❌ Не удалось отправить: {e}")


# ── Запуск ────────────────────────────────────
if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()
