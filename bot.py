import json
import os
import telebot

API_TOKEN = os.getenv("BOT_TOKEN")
if not API_TOKEN:
    raise RuntimeError("Не задана переменная окружения BOT_TOKEN")

NOTES_FILE = os.getenv("NOTES_FILE", "notes.json")
bot = telebot.TeleBot(API_TOKEN)


def load_notes():
    if not os.path.exists(NOTES_FILE):
        return {}
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
        except json.JSONDecodeError:
            return {}


def save_notes(data):
    folder = os.path.dirname(NOTES_FILE)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


notes_by_user = load_notes()


def get_user_notes(user_id):
    key = str(user_id)
    if key not in notes_by_user or not isinstance(notes_by_user[key], list):
        notes_by_user[key] = []
    return notes_by_user[key]


@bot.message_handler(commands=["start"])
def cmd_start(message):
    name = message.from_user.first_name or "друг"
    bot.reply_to(
        message,
        f"Привет, {name}! Бот запущен и сохраняет заметки в файл.\n\n"
        "Команды:\n"
        "/add <текст> — добавить заметку\n"
        "/list — показать заметки\n"
        "/clear — очистить заметки",
    )


@bot.message_handler(commands=["add"])
def cmd_add(message):
    text = message.text.replace("/add", "", 1).strip()
    if not text:
        bot.reply_to(message, "Напиши текст после /add. Например: /add Купить хлеб")
        return
    user_notes = get_user_notes(message.from_user.id)
    user_notes.append(text)
    save_notes(notes_by_user)
    bot.reply_to(message, f"Сохранил: «{text}»")


@bot.message_handler(commands=["list"])
def cmd_list(message):
    user_notes = get_user_notes(message.from_user.id)
    if not user_notes:
        bot.reply_to(message, "Заметок пока нет.")
        return
    items = "\n".join(f"{i}. {n}" for i, n in enumerate(user_notes, 1))
    bot.reply_to(message, f"Твои заметки:\n\n{items}")


@bot.message_handler(commands=["clear"])
def cmd_clear(message):
    notes_by_user[str(message.from_user.id)] = []
    save_notes(notes_by_user)
    bot.reply_to(message, "Список заметок очищен.")


if __name__ == "__main__":
    bot.infinity_polling(skip_pending=True)
