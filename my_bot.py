import telebot
from telebot import types
import json
import os
import threading
import time

# --- 1. НАСТРОЙКИ ---
TOKEN = '8620115624:AAF5SY-qDBSsTFlMEr4KcuNCHZUipGN2cY8'
bot = telebot.TeleBot(TOKEN)
DATA_FILE = 'ultimate_bot_db.json'

# --- 2. СИСТЕМА СОХРАНЕНИЯ (JSON) ---
def load_db():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            try: return {int(k): v for k, v in json.load(f).items()}
            except: return {}
    return {}

def save_db():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(user_data, f, ensure_ascii=False, indent=4)

user_data = load_db()

# --- 3. КЛАВИАТУРЫ ---
def get_main_menu(uid):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton("📊 Профиль (Личное)"), types.KeyboardButton("📸 Эстетика (Альбомы)"))
    markup.add(types.KeyboardButton("📅 Задачи (ToDo List)"), types.KeyboardButton("🔔 Напоминания (Таймер)"))
    markup.add(types.KeyboardButton("📔 Записная книжка"), types.KeyboardButton("🔄 Переавторизация"))
    return markup

# --- 4. СТАРТ И РЕГИСТРАЦИЯ ---
@bot.message_handler(commands=['start'])
def start(message):
    cid = message.chat.id
    if cid in user_data:
        bot.send_message(cid, f"С возвращением, {user_data[cid]['name']}!", reply_markup=get_main_menu(cid))
    else:
        msg = bot.send_message(cid, "Привет! Введи ник для регистрации:", reply_markup=types.ReplyKeyboardRemove())
        bot.register_next_step_handler(msg, register)

def register(message):
    cid = message.chat.id
    user_data[cid] = {
        'name': message.text, 'albums': {}, 'tasks': [], 'notes': [], 'timer_on': False
    }
    save_db()
    bot.send_message(cid, "Регистрация завершена!", reply_markup=get_main_menu(cid))

# --- 5. ПРОФИЛЬ ---
@bot.message_handler(func=lambda m: m.text == "📊 Профиль (Личное)")
def profile(m):
    d = user_data.get(m.chat.id, {})
    total_photos = sum(len(phs) for phs in d.get('albums', {}).values())
    tasks_count = len(d.get('tasks', []))
    res = f"👤 *Имя:* {d.get('name')}\n📸 *Фото в альбоме:* {total_photos}\n📅 *Задачи:* {tasks_count}"
    bot.send_message(m.chat.id, res, parse_mode="Markdown", reply_markup=get_main_menu(m.chat.id))