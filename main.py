from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import database as db

TOKEN = "8940713842:AAG7GGyH2o9JaqxH2vgVUHsvrDG_Je9VRKc"

# --- Клавиатуры ---
def main_keyboard():
    return ReplyKeyboardMarkup([
        ["Набрать массу", "Сбросить лишние кг"],
        ["Наладить питание", "Мой профиль"],
        ["Заполнить профиль", "Помощь"]
    ], resize_keyboard=True)

def goal_keyboard():
    return ReplyKeyboardMarkup([
        ["Набор массы"],
        ["Похудение"],
        ["Поддержание"]
    ], resize_keyboard=True)

# --- Обработчики ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    first_name = user.first_name
    username = user.username

    if not db.user_exists(user_id):
        db.add_user(user_id, first_name, username)
        await update.message.reply_text(
            f"Привет, {first_name}! 👋\n"
            "Я бот-помощник по питанию и тренировкам.\n"
            "Заполни профиль, чтобы я мог давать точные советы.",
            reply_markup=main_keyboard()
        )
    else:
        await update.message.reply_text(
            f"С возвращением, {first_name}! 👋",
            reply_markup=main_keyboard()
        )

async def profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data = db.get_full_user(user_id)

    if user_data:
        msg = (f"🧑‍💻 Ваш профиль:\n"
               f"Имя: {user_data[1]}\n"
               f"Юзернейм: @{user_data[2] if user_data[2] else 'нет'}\n"
               f"Возраст: {user_data[3] if user_data[3] else 'не указан'}\n"
               f"Вес: {user_data[4] if user_data[4] else 'не указан'} кг\n"
               f"Рост: {user_data[5] if user_data[5] else 'не указан'} см\n"
               f"Пол: {user_data[6] if user_data[6] else 'не указан'}\n"
               f"Цель: {user_data[7] if user_data[7] else 'не указана'}")
    else:
        msg = "Профиль не найден. Напиши /start"

    await update.message.reply_text(msg, reply_markup=main_keyboard())

async def edit_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['profile_step'] = 'age'
    await update.message.reply_text(
        "Давай заполним твой профиль.\n"
        "Сколько тебе лет? (число)",
        reply_markup=main_keyboard()
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text

    # --- Диалог заполнения профиля ---
    if 'profile_step' in context.user_data:
        step = context.user_data['profile_step']

        if step == 'age':
            try:
                age = int(text)
                db.save_user_data(user_id, 'age', age)
                context.user_data['profile_step'] = 'weight'
                await update.message.reply_text(
                    "Отлично! Теперь укажи свой вес (в кг, число):"
                )
            except ValueError:
                await update.message.reply_text("Введи число, братан. Сколько тебе лет?")

        elif step == 'weight':
            try:
                weight = float(text.replace(',', '.'))
                db.save_user_data(user_id, 'weight', weight)
                context.user_data['profile_step'] = 'height'
                await update.message.reply_text(
                    "Хорошо. Теперь укажи свой рост (в см, число):"
                )
            except ValueError:
                await update.message.reply_text("Введи вес числом, братан.")

        elif step == 'height':
            try:
                height = float(text.replace(',', '.'))
                db.save_user_data(user_id, 'height', height)
                context.user_data['profile_step'] = 'gender'
                await update.message.reply_text(
                    "Теперь укажи пол (мужской/женский):"
                )
            except ValueError:
                await update.message.reply_text("Введи рост числом, братан.")

        elif step == 'gender':
            if text.lower() in ['мужской', 'женский', 'м', 'ж']:
                gender = 'мужской' if text.lower() in ['мужской', 'м'] else 'женский'
                db.save_user_data(user_id, 'gender', gender)
                context.user_data['profile_step'] = 'goal'
                await update.message.reply_text(
                    "Отлично! Теперь выбери цель:",
                    reply_markup=goal_keyboard()
                )
            else:
                await update.message.reply_text("Напиши 'мужской' или 'женский'.")

        elif step == 'goal':
            if text in ["Набор массы", "Похудение", "Поддержание"]:
                goal_map = {
                    "Набор массы": "набор массы",
                    "Похудение": "похудение",
                    "Поддержание": "поддержание"
                }
                db.save_user_data(user_id, 'goal', goal_map[text])
                context.user_data.pop('profile_step')
                await update.message.reply_text(
                    "✅ Профиль полностью заполнен!\n"
                    "Вот что получилось:"
                )
                await profile(update, context)
            else:
                await update.message.reply_text(
                    "Используй кнопки внизу!",
                    reply_markup=goal_keyboard()
                )
        return

    # --- Обычные кнопки ---
    if text == "Набрать массу":
        await update.message.reply_text(
            "💪 Для набора массы нужен профицит калорий, силовые тренировки и белок.",
            reply_markup=main_keyboard()
        )
    elif text == "Сбросить лишние кг":
        await update.message.reply_text(
            "🏃 Для похудения нужен дефицит калорий и регулярная активность.",
            reply_markup=main_keyboard()
        )
    elif text == "Наладить питание":
        await update.message.reply_text(
            "🥗 Начни с режима: 3-4 приёма пищи, белок, овощи и вода.",
            reply_markup=main_keyboard()
        )
    elif text == "Мой профиль":
        await profile(update, context)
    elif text == "Заполнить профиль":
        await edit_profile(update, context)
    elif text == "Помощь":
        await update.message.reply_text(
            "Я умею:\n"
            "- Давать советы по набору массы\n"
            "- Помогать с похудением\n"
            "- Налаживать питание\n"
            "- Показывать и заполнять профиль",
            reply_markup=main_keyboard()
        )
    else:
        await update.message.reply_text(
            "Используй кнопки, братан!",
            reply_markup=main_keyboard()
        )

# --- Запуск ---
app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

print("Бот запущен...")
app.run_polling()
