import telebot
from config import *
from logic import *

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def handle_start(message):
    bot.send_message(message.chat.id, "Привет! Я бот, который может показывать города на карте. Напиши /help для списка команд.")

@bot.message_handler(commands=['help'])
def handle_help(message):

    text = (
        "Доступные команды:\n"
        "/start - Запустить бота\n"
        "/help - Показать это меню\n"
        "/show_city [город] - Показать один город на карте\n"
        "/remember_city [город] - Сохранить город в вашу базу данных\n"
        "/show_my_cities - Показать карту со всеми вашими сохраненными городами"
    )
    bot.send_message(message.chat.id, text)

@bot.message_handler(commands=['show_city'])
def handle_show_city(message):
  
    commands_args = message.text.split()
    
    if len(commands_args) < 2:
        bot.send_message(message.chat.id, "Пожалуйста, укажите название города. Пример: /show_city Paris")
        return
        
    city_name = commands_args[-1]
    
    try:
    
        image_path = manager.create_graph(city_name) 
      
        with open(image_path, 'rb') as photo:
            bot.send_photo(message.chat.id, photo)
    except Exception as e:
        bot.send_message(message.chat.id, "Не удалось найти или отрисовать этот город. Проверьте название на английском.")

@bot.message_handler(commands=['remember_city'])
def handle_remember_city(message):
    user_id = message.chat.id
    commands_args = message.text.split()
    
    if len(commands_args) < 2:
        bot.send_message(message.chat.id, "Пожалуйста, укажите название города. Пример: /remember_city London")
        return
        
    city_name = commands_args[-1]
    if manager.add_city(user_id, city_name):
        bot.send_message(message.chat.id, f'Город {city_name} успешно сохранен!')
    else:
        bot.send_message(message.chat.id, 'Такого города я не знаю. Убедись, что он написан на английском!')

@bot.message_handler(commands=['show_my_cities'])
def handle_show_visited_cities(message):
    cities = manager.select_cities(message.chat.id)
    
    if not cities:
        bot.send_message(message.chat.id, "Вы еще не сохранили ни одного города. Используйте /remember_city [город]")
        return

    try:

        image_path = manager.create_grapth_with_cities(cities)
        
        with open(image_path, 'rb') as photo:
            bot.send_photo(message.chat.id, photo)
    except Exception as e:
        bot.send_message(message.chat.id, f"Произошла ошибка при генерации карты вашей коллекции городов.")


if __name__=="__main__":
    manager = DB_Map(DATABASE)
    bot.polling(none_stop=True)
