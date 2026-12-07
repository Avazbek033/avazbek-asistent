import asyncio
import json
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import BusinessConnection, Message

TOKEN = "9206552096:AAGzYswPHMWNV2wLtsYsDbmDzpMykKof2rA"
ADMIN_ID = 5479891028
TEXT_FILE = "javob_matni.json"

bot = Bot(token=TOKEN)
dp = Dispatcher()

active_connections: dict[str, BusinessConnection] = {}


def get_reply_text() -> str:
  if os.path.exists(TEXT_FILE):
    with open(TEXT_FILE, "r", encoding="utf-8") as f:
      return json.load(f).get("text", "Assalomu alaykum! Hozir bandman.")
  return "Assalomu alaykum! Hozir bandman."


def set_reply_text(new_text: str):
  with open(TEXT_FILE, "w", encoding="utf-8") as f:
    json.dump({"text": new_text}, f, ensure_ascii=False)


@dp.message(Command("start"))
async def cmd_start(message: Message):
  if message.from_user and message.from_user.id == ADMIN_ID:
    await message.answer(
        f"👋 Salom! Hozirgi avtomatik javob matni:\n\n"
        f"💬 <b>{get_reply_text()}</b>\n\n"
        f"Matnni o'zgartirish uchun menga shunchaki yangi gapni yuboring.",
        parse_mode="HTML",
    )


@dp.message(F.text)
async def update_text_from_admin(message: Message):
  if message.from_user and message.from_user.id == ADMIN_ID:
    set_reply_text(message.text)
    await message.answer(
        f"✅ Avtomatik javob matni yangilandi:\n\n💬 {message.text}"
    )


@dp.business_connection()
async def on_business_connection(connection: BusinessConnection):
  if connection.is_enabled:
    active_connections[str(connection.user.id)] = connection
    print(f"[+] Biznes ulanish faollashdi: {connection.id}")
  else:
    active_connections.pop(str(connection.user.id), None)
    print(f"[-] Biznes ulanish o'chirildi: {connection.id}")


@dp.business_message()
async def on_business_message(message: Message):
  if not message.business_connection_id:
    return

  conn = active_connections.get(str(message.chat.id))
  if conn and message.from_user and message.from_user.id == conn.user.id:
    return

  if message.text:
    await bot.send_message(
        chat_id=message.chat.id,
        text=get_reply_text(),
        business_connection_id=message.business_connection_id,
    )


async def main():
  print("Avazbek asistent ishga tushdi...")
  await dp.start_polling(
      bot, allowed_updates=["message", "business_connection", "business_message"]
  )


if __name__ == "__main__":
  asyncio.run(main())