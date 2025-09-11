import asyncio
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, URLInputFile, User
from aiogram.utils.media_group import MediaGroupBuilder

from cache import NotFoundTodayData, load_cache, load_users, refresh_cache, save_users
from env import BOT_TOKEN, SCHEDULE_TIME, SITE_URL
from extractor import crawl_website

logging.basicConfig(level=logging.INFO)


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def build_message(data: list[str]):
    media = MediaGroupBuilder()
    for item in data:
        if item.startswith("http") and (len(media._media) < 10):
            media.add_photo(media=URLInputFile(item))
        else:
            media.caption = (media.caption + "\n" if media.caption else "") + item
    return media.build()


async def send_data(user_id: int, data: list[str]):
    try:
        media = build_message(data)
        await bot.send_media_group(chat_id=user_id, media=media)
        logging.info(f"메시지 전송 성공: {user_id}")
    except Exception as e:
        logging.error(f"메시지 전송 실패 {user_id}: {e}")
        await bot.send_message(
            chat_id=user_id, text="❌ 메시지 전송 중 오류가 발생했습니다."
        )


async def send_to_all_users(data: list[str]):
    await asyncio.gather(*[send_data(user_id, data) for user_id in load_users()])


@dp.message(Command("start"))
async def start_handler(message: Message):
    assert isinstance(message.from_user, User)
    user_id = message.from_user.id
    users = load_users()

    if user_id not in users:
        users.append(user_id)
        save_users(users)
        await message.reply(
            f"🎉 환영합니다! 봇에 등록되었습니다.\n"
            f"매일 {SCHEDULE_TIME}에 {SITE_URL} 의 최신 소식을 알려드릴게요!"
        )
    else:
        await message.reply(
            f"이미 등록된 사용자입니다! 매일 {SCHEDULE_TIME}에 소식을 받으실 수 있습니다."
        )


@dp.message(Command("stop"))
async def stop_handler(message: Message):
    assert isinstance(message.from_user, User)
    user_id = message.from_user.id
    users = load_users()
    users.remove(user_id)
    save_users(users)
    await message.reply("알림 서비스에서 해지되었습니다.")


@dp.message(Command("today"))
async def today_handler(message: Message):
    assert isinstance(message.from_user, User)
    user_id = message.from_user.id

    try:
        # 1초 내에 데이터를 가져올 수 있는지 확인
        try:
            content = await asyncio.wait_for(load_cache(), timeout=1.0)
            # 1초 이내에 가져온 경우 바로 전송
            await message.reply_media_group(media=build_message(content))
        except asyncio.TimeoutError:
            # 1초 이상 걸리는 경우 진행 상황 알림 후 데이터 전송
            await message.reply("🔄 오늘의 데이터를 가져오는 중...")
            content = await load_cache()
            await send_data(user_id, content)
    except NotFoundTodayData:
        await message.reply(
            "⚠️ 오늘의 글이 아직 올라오지 않은 것 같습니다.\n"
            f"{SITE_URL} 에서 직접 확인해 주세요."
        )
    except Exception as e:
        logging.error(f"명령 처리 중 오류: {e}")
        await message.reply("❌ 데이터를 가져오는 중 오류가 발생했습니다.")


@dp.message(Command("refresh"))
async def refresh_handler(message: Message):
    assert isinstance(message.from_user, User)
    user_id = message.from_user.id

    try:
        await message.reply("🔄 캐시를 새로고침하는 중...")

        await refresh_cache()
        content = await crawl_website(SITE_URL)
        await send_data(user_id, content)
    except NotFoundTodayData:
        await message.reply(
            "⚠️ 오늘의 글이 아직 올라오지 않은 것 같습니다.\n"
            f"{SITE_URL} 에서 직접 확인해 주세요."
        )
    except Exception as e:
        logging.error(f"명령 처리 중 오류: {e}")
        await message.reply("❌ 데이터를 가져오는 중 오류가 발생했습니다.")


@dp.message(Command("help"))
async def help_handler(message: Message):
    help_text = (
        "📋 사용 가능한 명령어:\n"
        "/start - 알림 서비스 등록\n"
        "/stop - 알림 서비스 해지\n"
        "/today - 오늘의 데이터 확인\n"
        "/help - 도움말 표시"
    )
    await message.reply(help_text)


def notice_if_saturday(data: list[str]) -> list[str]:
    if datetime.now().weekday() == 5:  # 토요일
        return data + ["📢 토요일인 오늘은 15시까지 영업입니다!"]
    return data


async def daily_crawl_and_send():
    try:
        if datetime.now().weekday() == 6:  # 일요일에는 실행하지 않음
            logging.info("오늘은 일요일입니다. 크롤링 및 전송 작업을 건너뜁니다.")
            return
        logging.info("일일 크롤링 및 전송 작업 시작")
        await refresh_cache()
        await send_to_all_users(notice_if_saturday(await load_cache()))
        logging.info("일일 작업 완료")
    except NotFoundTodayData as e:
        logging.warning(f"오늘의 데이터를 찾을 수 없음: {e}")
        await send_to_all_users(
            [
                "⚠️ 오늘의 글이 아직 올라오지 않은 것 같습니다.",
                SITE_URL + " 에서 직접 확인해 주세요.",
            ]
        )


async def main():
    # 스케줄러 시작
    from scheduler import setup_scheduler

    scheduler = setup_scheduler()
    scheduler.start()
    logging.info("APScheduler가 시작되었습니다.")

    # 봇 시작
    logging.info("봇이 시작되었습니다...")
    try:
        await dp.start_polling(bot)
    finally:
        scheduler.shutdown()
        logging.info("스케줄러가 종료되었습니다.")


if __name__ == "__main__":
    asyncio.run(main())
