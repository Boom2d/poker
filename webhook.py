import os
import json
from aiogram import Bot, Dispatcher
from aiogram.types import Update

from handlers import register_handlers

TOKEN = os.getenv("TELEGRAM_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()
register_handlers(dp)


async def lambda_handler(event, context):
    update = Update.model_validate(json.loads(event["body"]))
    await dp.feed_update(bot, update)

    return {"statusCode": 200, "body": "ok"}
