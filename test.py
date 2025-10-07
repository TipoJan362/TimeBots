import telebot
from telebot import types
from config import api_token
import json
from datetime import date, time, datetime

TOKEN = api_token
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(message.chat.id, "Hello! I'm TipoBot! :3")

    keyboard = generate_keyboard()
    bot.send_message(message.chat.id, "Кнопочки тут?", reply_markup=keyboard)
    
@bot.message_handler(func=lambda call: True)
def handle_button_click(call):
    bot.send_message(call.message.chat.id, text=f"Вы выбрали кнопку {call.data}")

def generate_keyboard():
    keyboard = types.InlineKeyboardMarkup()
    
    for i in range(1, 5):
        button = types.InlineKeyboardButton(text=f"копочка {i}", callback_data=f"{i}")
        keyboard.add(button)

    return keyboard


if __name__ == "__main__":
    bot.polling(non_stop=True)