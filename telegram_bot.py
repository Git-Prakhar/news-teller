from aiogram import Dispatcher, F, types, Bot
import json

with open("keys.json", "r") as f:
    keys = json.load(f)

bot = Bot(token=keys["TELEGRAM_BOT_TOKEN"], parse_mode="HTML")
dp = Dispatcher()

@dp.message(F.text == "chatid")
async def send_chat_id(message: types.Message):
    await message.answer(f"{message.chat.id}")

async def start_bot():
    print("Bot starting...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot, drop_pending_updates=True)
    except Exception as e:
        print(f"Error starting bot: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    import asyncio
    asyncio.run(start_bot())