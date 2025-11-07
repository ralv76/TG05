import asyncio
import os
import requests
import random
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from dotenv import load_dotenv

# Загрузка переменных из .env файла
load_dotenv()

TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
THE_CAT_API_KEY = os.getenv('THE_CAT_API_KEY')
NASA_API_KEY = os.getenv('NASA_API_KEY')

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Переменная для хранения выбранного API
user_states = {}

# Функции для работы с The Cat API
def get_cat_breeds():
    """Получение списка всех пород кошек"""
    url = "https://api.thecatapi.com/v1/breeds"
    headers = {"x-api-key": THE_CAT_API_KEY}
    response = requests.get(url, headers=headers)
    return response.json()

def get_cat_image_by_breed(breed_id):
    """Получение изображения кошки по ID породы"""
    url = f"https://api.thecatapi.com/v1/images/search?breed_ids={breed_id}"
    headers = {"x-api-key": THE_CAT_API_KEY}
    response = requests.get(url, headers=headers)
    data = response.json()
    return data[0]['url']

def get_breed_info(breed_name):
    """Получение информации о породе кошки"""
    breeds = get_cat_breeds()
    for breed in breeds:
        if breed['name'].lower() == breed_name.lower():
            return breed
    return None

def get_random_cat():
    """Получение случайного изображения кошки"""
    url = "https://api.thecatapi.com/v1/images/search"
    headers = {"x-api-key": THE_CAT_API_KEY}
    response = requests.get(url, headers=headers)
    data = response.json()
    return data[0]['url']

# Функции для работы с NASA API
def get_random_apod():
    """Получение случайного космического изображения дня"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365)
    random_date = start_date + (end_date - start_date) * random.random()
    date_str = random_date.strftime("%Y-%m-%d")

    url = f'https://api.nasa.gov/planetary/apod?api_key={NASA_API_KEY}&date={date_str}'
    response = requests.get(url)
    return response.json()

def get_today_apod():
    """Получение сегодняшнего космического изображения дня"""
    url = f'https://api.nasa.gov/planetary/apod?api_key={NASA_API_KEY}'
    response = requests.get(url)
    return response.json()

# Обработчики команд
@dp.message(CommandStart())
async def start_command(message: Message):
    """Обработчик команды /start"""
    welcome_text = (
        "👋 Привет! Я бот для работы с разными API.\n\n"
        "📋 Доступные команды:\n"
        "/cats - Работа с The Cat API (кошки)\n"
        "/nasa - Работа с NASA API (космос)\n"
        "/help - Помощь\n\n"
        "Выберите источник данных для работы!"
    )
    await message.answer(welcome_text)

@dp.message(Command("help"))
async def help_command(message: Message):
    """Обработчик команды /help"""
    help_text = (
        "📖 Помощь по использованию бота:\n\n"
        "🐱 **The Cat API** (/cats):\n"
        "- Просто напишите название породы кошки\n"
        "- Или используйте /random_cat для случайного кота\n\n"
        "🚀 **NASA API** (/nasa):\n"
        "- /random_apod - случайное космическое фото\n"
        "- /today_apod - сегодняшнее космическое фото\n\n"
        "⚡ Для смены источника используйте:\n"
        "/cats или /nasa"
    )
    await message.answer(help_text)

@dp.message(Command("cats"))
async def cats_command(message: Message):
    """Обработчик команды /cats - выбор работы с кошками"""
    user_states[message.from_user.id] = 'cats'
    cats_text = (
        "🐱 Выбран режим работы с The Cat API\n\n"
        "📝 Просто напишите название породы кошки (например: 'Siamese', 'Persian', 'Maine Coon')\n"
        "🎲 Или используйте /random_cat для случайного котика\n\n"
        "Доступные команды:\n"
        "/random_cat - случайный котик\n"
        "/nasa - переключиться на NASA API\n"
        "/help - помощь"
    )
    await message.answer(cats_text)

@dp.message(Command("nasa"))
async def nasa_command(message: Message):
    """Обработчик команды /nasa - выбор работы с NASA"""
    user_states[message.from_user.id] = 'nasa'
    nasa_text = (
        "🚀 Выбран режим работы с NASA API\n\n"
        "Доступные команды:\n"
        "/random_apod - случайное космическое фото\n"
        "/today_apod - сегодняшнее космическое фото\n"
        "/cats - переключиться на The Cat API\n"
        "/help - помощь"
    )
    await message.answer(nasa_text)

@dp.message(Command("random_cat"))
async def random_cat_command(message: Message):
    """Обработчик команды /random_cat - случайный котик"""
    try:
        cat_image_url = get_random_cat()
        await message.answer_photo(
            photo=cat_image_url, 
            caption="🐱 Вот ваш случайный котик!"
        )
    except Exception as e:
        await message.answer("😿 Не удалось получить изображение котика. Попробуйте позже.")

@dp.message(Command("random_apod"))
async def random_apod_command(message: Message):
    """Обработчик команды /random_apod - случайное космическое фото"""
    try:
        apod = get_random_apod()
        photo_url = apod['url']
        title = apod['title']
        explanation = apod.get('explanation', '')[:500] + "..." if len(apod.get('explanation', '')) > 500 else apod.get('explanation', '')
        
        caption = f"🚀 {title}\n\n{explanation}"
        await message.answer_photo(photo=photo_url, caption=caption)
    except Exception as e:
        await message.answer("❌ Не удалось получить космическое изображение. Попробуйте позже.")

@dp.message(Command("today_apod"))
async def today_apod_command(message: Message):
    """Обработчик команды /today_apod - сегодняшнее космическое фото"""
    try:
        apod = get_today_apod()
        photo_url = apod['url']
        title = apod['title']
        explanation = apod.get('explanation', '')[:500] + "..." if len(apod.get('explanation', '')) > 500 else apod.get('explanation', '')
        
        caption = f"🚀 {title} (Сегодня)\n\n{explanation}"
        await message.answer_photo(photo=photo_url, caption=caption)
    except Exception as e:
        await message.answer("❌ Не удалось получить сегодняшнее космическое изображение. Попробуйте позже.")

@dp.message()
async def handle_text_message(message: Message):
    """Обработчик текстовых сообщений"""
    user_id = message.from_user.id
    text = message.text.strip()
    
    # Если пользователь не выбрал режим, предлагаем выбрать
    if user_id not in user_states:
        await message.answer("🤔 Пожалуйста, сначала выберите источник данных:\n/cats - для кошек\n/nasa - для космоса")
        return
    
    current_mode = user_states[user_id]
    
    if current_mode == 'cats':
        # Обработка запросов пород кошек
        try:
            breed_info = get_breed_info(text)
            if breed_info:
                cat_image_url = get_cat_image_by_breed(breed_info['id'])
                info = (
                    f"🐱 Порода: {breed_info['name']}\n"
                    f"📝 Описание: {breed_info['description']}\n"
                    f"⏳ Продолжительность жизни: {breed_info['life_span']} лет\n"
                    f"🏷️ Темперамент: {breed_info.get('temperament', 'Не указан')}"
                )
                await message.answer_photo(photo=cat_image_url, caption=info)
            else:
                await message.answer(
                    "❌ Порода не найдена. Попробуйте еще раз.\n"
                    "📋 Популярные породы: Siamese, Persian, Maine Coon, Bengal, Ragdoll\n"
                    "🎲 Или используйте /random_cat для случайного котика"
                )
        except Exception as e:
            await message.answer("😿 Произошла ошибка при поиске породы. Попробуйте позже.")
    
    elif current_mode == 'nasa':
        await message.answer(
            "🚀 В режиме NASA API используйте команды:\n"
            "/random_apod - случайное космическое фото\n"
            "/today_apod - сегодняшнее космическое фото\n"
            "/cats - переключиться на кошек"
        )

async def main():
    """Основная функция запуска бота"""
    print("Бот запущен!")
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())

