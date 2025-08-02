import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from config import BOT_TOKEN, ADMIN_ID
from db import async_session, User, text as Complaint, BASE, engine

from sqlalchemy import select

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


kb = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="/start")],
        [KeyboardButton(text="/add_text")],
        [KeyboardButton(text="/see_text")]
    ],
    resize_keyboard=True
)


class ComplaintStates(StatesGroup):
    waiting_for_text = State()


@dp.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    async with async_session() as session:
        async with session.begin():
            user = await session.get(User, message.from_user.id)
            if not user:
                user = User(
                    user_id=message.from_user.id,
                    username=message.from_user.username,
                    Text="",
                )
                session.add(user)
        await session.commit()
    await message.answer("Добро пожаловать в книгу жалоб!", reply_markup=kb)

@dp.message(F.text == "/add_text")
async def cmd_add_complaint(message: Message, state: FSMContext):
    await state.set_state(ComplaintStates.waiting_for_text)
    await message.answer("Напишите вашу жалобу:", reply_markup=ReplyKeyboardRemove())


@dp.message(ComplaintStates.waiting_for_text)
async def save_complaint(message: Message, state: FSMContext):
    async with async_session() as session:
        new_complaint = Complaint(
            user_id=message.from_user.id,
            text=message.text
        )
        session.add(new_complaint)
        await session.commit()
    await message.answer("Ваша жалоба сохранена. Спасибо!", reply_markup=kb)
    await state.clear()


@dp.message(F.text == "/see_tex")
async def cmd_see_complaints(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("У вас нет доступа к этой команде.")
        return

    async with async_session() as session:
        result = await session.execute(select(Complaint))
        complaints = result.scalars().all()

    if complaints:
        response = "\n\n".join(
            [f"ID: {c.id}\nUser ID: {c.user_id}\nЖалоба: {c.text}" for c in complaints]
        )
    else:
        response = "Жалоб пока нет."

    await message.answer(response)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(BASE.metadata.create_all)


async def main():
    await init_db()
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())