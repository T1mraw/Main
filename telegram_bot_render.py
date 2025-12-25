"""
╔══════════════════════════════════════════════════════════════════════════╗
║ 🌐 TELEGRAM BOT для RENDER.COM (бесплатный хостинг)                     ║
║──────────────────────────────────────────────────────────────────────────║
║ Работает 24/7 онлайн без твоего компьютера!                             ║
╚══════════════════════════════════════════════════════════════════════════╝

📦 УСТАНОВКА:

1. Создай репозиторий на GitHub
2. Загрузи этот файл (main.py) и requirements.txt
3. Зарегистрируйся на render.com
4. Создай новый Web Service из твоего GitHub репо
5. Добавь переменную окружения: BOT_TOKEN = токен от @BotFather
6. Deploy!

requirements.txt:
python-telegram-bot==20.7
flask==3.0.0
"""

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
from flask import Flask, request
import os
import json
from datetime import datetime
import threading

# ============= НАСТРОЙКИ =============
BOT_TOKEN = os.environ.get("BOT_TOKEN", "ВАШ_ТОКЕН")
PORT = int(os.environ.get("PORT", 8080))
WEBHOOK_URL = os.environ.get("WEBHOOK_URL", "")  # Например: https://your-app.onrender.com

# ============= ДАННЫЕ =============
stats = {
    "balance": 0.0,
    "total_spent": 0.0,
    "success": 0,
    "fails": 0,
    "start_time": None,
    "last_purchase": None,
    "admin_ids": []
}

# Flask для health check
app_flask = Flask(__name__)

@app_flask.route('/')
def home():
    return """
    <h1>🤖 FREE NAKL Bot активен!</h1>
    <p>✅ Бот работает онлайн 24/7</p>
    <p>📊 Статистика:</p>
    <ul>
        <li>Успешных покупок: {}</li>
        <li>Неудачных: {}</li>
        <li>Баланс: {:.2f}G</li>
        <li>Потрачено: {:.2f}G</li>
    </ul>
    """.format(stats["success"], stats["fails"], stats["balance"], stats["total_spent"])

@app_flask.route('/health')
def health():
    return {"status": "ok", "stats": stats}

# ============= TELEGRAM BOT =============
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user_id = update.effective_user.id
    
    # Добавляем админа
    if user_id not in stats["admin_ids"]:
        stats["admin_ids"].append(user_id)
    
    keyboard = [
        [InlineKeyboardButton("📊 Статистика", callback_data="stats")],
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh")],
        [InlineKeyboardButton("🗑️ Сбросить", callback_data="reset")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_msg = f"""
🤖 <b>FREE NAKL BOT V3 (ONLINE)</b>
{'='*30}

✅ <b>Бот работает онлайн 24/7!</b>

📱 <b>Твой ID:</b> <code>{user_id}</code>
🔑 <b>Токен бота:</b> <code>{BOT_TOKEN[:20]}...</code>

<b>📝 Настройка скрипта:</b>

1. Замени в скрипте:
   <code>String chatId = "{user_id}";</code>
   
2. И токен:
   <code>String token2 = "{BOT_TOKEN}";</code>

3. Запускай скрипт - уведомления придут сюда!

<b>Команды:</b>
/stats - Статистика
/reset - Сброс данных
/help - Помощь
"""
    
    await update.message.reply_text(
        welcome_msg,
        parse_mode="HTML",
        reply_markup=reply_markup
    )

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику"""
    query = update.callback_query if update.callback_query else None
    
    if stats["start_time"]:
        uptime = datetime.now() - datetime.fromisoformat(stats["start_time"])
        uptime_str = f"{uptime.days}д {uptime.seconds//3600}ч {(uptime.seconds//60)%60}м"
    else:
        uptime_str = "Ожидание запуска"
    
    last_purchase = stats.get("last_purchase", "Нет покупок")
    if last_purchase and last_purchase != "Нет покупок":
        try:
            last_time = datetime.fromisoformat(last_purchase)
            last_purchase = last_time.strftime("%d.%m %H:%M:%S")
        except:
            pass
    
    success_rate = 0
    total = stats["success"] + stats["fails"]
    if total > 0:
        success_rate = (stats["success"] / total) * 100
    
    avg_spent = 0
    if stats["success"] > 0:
        avg_spent = stats["total_spent"] / stats["success"]
    
    stats_msg = f"""
📊 <b>СТАТИСТИКА FREE NAKL</b>
{'='*35}

💰 <b>Баланс:</b> <code>{stats['balance']:.2f}G</code>
📉 <b>Всего потрачено:</b> <code>{stats['total_spent']:.2f}G</code>
💵 <b>Средний чек:</b> <code>{avg_spent:.2f}G</code>

✅ <b>Успешных покупок:</b> {stats['success']}
❌ <b>Неудачных попыток:</b> {stats['fails']}
📊 <b>Всего попыток:</b> {total}
📈 <b>Процент успеха:</b> {success_rate:.1f}%

⏱️ <b>Время работы:</b> {uptime_str}
🕐 <b>Последняя покупка:</b> {last_purchase}

🌐 <b>Статус:</b> Онлайн 24/7 ✅
"""
    
    keyboard = [
        [InlineKeyboardButton("🔄 Обновить", callback_data="refresh")],
        [InlineKeyboardButton("🗑️ Сбросить", callback_data="reset")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if query:
        await query.answer()
        try:
            await query.edit_message_text(stats_msg, parse_mode="HTML", reply_markup=reply_markup)
        except:
            await query.message.reply_text(stats_msg, parse_mode="HTML", reply_markup=reply_markup)
    else:
        await update.message.reply_text(stats_msg, parse_mode="HTML", reply_markup=reply_markup)

async def reset_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Сбросить статистику"""
    query = update.callback_query
    
    stats["success"] = 0
    stats["fails"] = 0
    stats["total_spent"] = 0.0
    stats["start_time"] = None
    stats["last_purchase"] = None
    
    await query.answer("✅ Статистика сброшена!", show_alert=True)
    await show_stats(update, context)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик кнопок"""
    query = update.callback_query
    
    if query.data == "stats" or query.data == "refresh":
        await show_stats(update, context)
    elif query.data == "reset":
        await reset_stats(update, context)

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help"""
    help_msg = """
📖 <b>ПОМОЩЬ - FREE NAKL BOT</b>
{'='*30}

<b>🤖 Команды бота:</b>
/start - Главное меню
/stats - Показать статистику
/reset - Сбросить данные
/help - Эта справка

<b>⚙️ Настройка:</b>

1. <b>Создай бота:</b>
   • Открой @BotFather в Telegram
   • Отправь /newbot
   • Придумай имя и username
   • Получи токен

2. <b>Хостинг на Render.com:</b>
   • Зарегистрируйся на render.com
   • New → Web Service → GitHub
   • Добавь переменную BOT_TOKEN
   • Deploy!

3. <b>В скрипте замени:</b>
   • chatId на свой ID
   • token2 на токен бота

<b>❓ Проблемы:</b>
• Не приходят сообщения → проверь chatId
• Бот не отвечает → проверь токен
• Нужна помощь → @ninjurok

<b>✨ Бот работает 24/7 онлайн!</b>
"""
    await update.message.reply_text(help_msg, parse_mode="HTML")

async def receive_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Принимает обновления от скрипта"""
    message = update.message
    if not message:
        return
    
    text = message.text or message.caption or ""
    
    # Запуск скрипта
    if "ЗАПУЩЕН" in text:
        stats["start_time"] = datetime.now().isoformat()
        if "Баланс:" in text:
            try:
                balance_str = text.split("Баланс:")[1].split("G")[0].strip()
                stats["balance"] = float(balance_str.replace(",", "."))
            except:
                pass
    
    # Покупки
    elif "ПОКУПКА" in text or "покупок" in text.lower():
        stats["last_purchase"] = datetime.now().isoformat()
        
        try:
            if "Удачных:" in text or "✅" in text:
                success_str = text.split("Удачных:")[1].split()[0] if "Удачных:" in text else text.split("✅")[1].split()[0]
                stats["success"] = int(success_str.strip())
            
            if "Неудачных:" in text or "❌" in text:
                fails_str = text.split("Неудачных:")[1].split()[0] if "Неудачных:" in text else text.split("❌")[1].split()[0]
                stats["fails"] = int(fails_str.strip())
            
            if "Потрачено:" in text or "потрачено" in text.lower():
                spent_str = text.split("отрачено:")[1].split("G")[0].strip()
                stats["total_spent"] = float(spent_str.replace(",", "."))
            
            if "баланс:" in text.lower() or "Баланс:" in text:
                balance_str = text.split("аланс:")[1].split("G")[0].strip()
                stats["balance"] = float(balance_str.replace(",", "."))
        except Exception as e:
            print(f"Ошибка парсинга: {e}")

# ============= ЗАПУСК =============
def run_flask():
    """Запуск Flask сервера"""
    app_flask.run(host='0.0.0.0', port=PORT)

def main():
    """Запуск бота"""
    print("🤖 Запуск бота...")
    print(f"🔑 Токен: {BOT_TOKEN[:20]}...")
    
    # Создаём приложение
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("stats", show_stats))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_handler))
    application.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, receive_update))
    
    # Запускаем Flask в отдельном потоке
    flask_thread = threading.Thread(target=run_flask, daemon=True)
    flask_thread.start()
    
    print(f"✅ Flask запущен на порту {PORT}")
    print("✅ Бот запущен и готов!")
    
    # Запускаем бота
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()