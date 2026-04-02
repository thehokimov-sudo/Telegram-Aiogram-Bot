 import logging
 from aiogram import Bot, Dispatcher, types
 from aiogram.utils import executor

 # TOKEN va ID
 API_TOKEN = '8700840014:AAEInMLqZYOCkorwmhclumgXFpmeN4MsZrM'
 ADMIN_ID = 5133363650
 CHANNELS = ['@x1hkmvv']

 logging.basicConfig(level=logging.INFO)
 bot = Bot(token=API_TOKEN)
 dp = Dispatcher(bot)
 kino_db = {} # Kinolar shu yerda saqlanadi

 @dp.message_handler(commands=['start'])
 async def start(m: types.Message):
     await m.answer(f"Salom {m.from_user.first_name}!\n🎬 Kino kodini yuboring.")

 @dp.message_handler(content_types=['video'])
 async def add_kino(m: types.Message):
     if m.from_user.id == ADMIN_ID:
         if m.caption:
             kino_db[m.caption] = m.video.file_id
             await m.answer(f"✅ Saqlandi! Kod: {m.caption}")
         else:
             await m.answer("⚠️ Videoning 'opisanie'siga kod yozing!")

 @dp.message_handler()
 async def check(m: types.Message):
     code = m.text
     if code in kino_db:
         await bot.send_video(m.from_user.id, kino_db[code], caption=f"Kino kodi: {code}")
     else:
         if m.from_user.id != ADMIN_ID:
             await m.answer("❌ Bunday kodli kino topilmadi.")

 if __name__ == '__main__':
     executor.start_polling(dp, skip_updates=True)
