import telebot
from telebot import types
from config import api_token
import json
from datetime import date, datetime, timedelta

# pip install pyTelegramBotAPI

TOKEN = api_token
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(message.chat.id, "Hello! I'm TipoBot! :3")

@bot.message_handler(commands=['show_dates'])
def handle_schedule(message):
    keyboard = generate_date_schedule()
    bot.send_message(message.chat.id, "Выберите дату:", reply_markup=keyboard)

def generate_date_schedule():
    keyboard = types.InlineKeyboardMarkup()
    days = []
    
    for d in range(7):
        days.append(date.today() + timedelta(days=3 + d))
        
    for button_text in days:
        callback_data = f"day: {button_text}"
        button = types.InlineKeyboardButton(text=f"{button_text}", callback_data=callback_data)
        keyboard.add(button)
    print(days)

    return keyboard

def generate_time_keyboard(chosen_date):
    keyboard = types.InlineKeyboardMarkup()
    times = ["10:00", "12:00", "15:00", "17:00"]
    # Убираем занятое время одной и той-же даты
    with open("data.json", "r", encoding="utf=8") as file:
        data = json.load(file)
        for appointment in data["appointments"]:
#            print(appointment["time"])
            if chosen_date.strip() == appointment["date"]:
                times.remove(appointment["time"])

    for button_text in times:
        callback_data = f"meeting: {chosen_date} {button_text}"
        button = types.InlineKeyboardButton(text=button_text, callback_data=callback_data)
        keyboard.add(button)
    
    return keyboard

@bot.callback_query_handler(func=lambda call: True)
def handle_callback_query(call):
    if call.data.startswith("day:"):
        chosen_date = call.data.replace("day:", "")
        bot.send_message(call.message.chat.id, f"Вы выбрали дату: {chosen_date}")

        keyboard = generate_time_keyboard(chosen_date)

        bot.send_message(call.message.chat.id, "Выберите время:", reply_markup=keyboard)

    elif call.data.startswith("meeting:"):
        data = call.data.replace("meeting:", "")
        chosen_data, chosen_time = data.split()[0], data.split()[1]
        add_appointment(chosen_data, chosen_time, call.message.chat.id)
        bot.send_message(call.message.chat.id, f"Вы записаны на {chosen_data} в {chosen_time}. Ждём вас!")

def add_appointment(date, time, client):
    try:
        with open("data.json", "r", encoding="utf=8") as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {"appointments": [], "review": []}

    new_appointment = {'date': date.strip(), 'time': time.strip(), 'client': client}
    data['appointments'].append(new_appointment)

    with open("data.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


@bot.message_handler(commands=['add_review'])
def handle_review(message):
    bot.send_message(message.chat.id, "Напишите нам отзыв:")
    bot.register_next_step_handler_by_chat_id(message.chat.id, say_review)

def say_review(message):
    review_text = message.text
    user_id = message.from_user.id

    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)
    except FileNotFoundError:
        data = {"appointments": [], "reviews": []}

    new_review = {"user_id": user_id, "review": review_text, "date": str(date.today())}
    data["review"].append(new_review)

    with open("data.json", "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    bot.send_message(message.chat.id, "Спасибо за ваш отзыв!")



if __name__ == "__main__":
    bot.polling(non_stop=True)