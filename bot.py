import asyncio
import json
import logging
import os

import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.filters import Command
from aiogram.types import Message, User
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)

bot_token = os.getenv("BOT_API_TOKEN")
site_url = os.getenv("SITE_URL")

assert isinstance(bot_token, str)
assert isinstance(site_url, str)

bot = Bot(token=bot_token)
dp = Dispatcher()

USERS_FILE = "users.json"


def load_users() -> list[int]:
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_users(users: list[int]):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)


async def crawl_website() -> str:
    try:
        async with aiohttp.ClientSession() as session:
            assert isinstance(site_url, str)
            async with session.get(site_url) as response:
                if response.status == 200:
                    html = await response.text()
                    soup = BeautifulSoup(html, "html.parser")

                    # 최신 포스트 제목 추출 (네이버 블로그 구조에 맞게 조정)
                    title_element = soup.find("title")
                    if title_element:
                        return f"📰 최신 업데이트: {title_element.get_text().strip()}"

                    # 대안: 메타 태그에서 제목 추출
                    meta_title = soup.find("meta", {"property": "og:title"})
                    if meta_title:
                        return (
                            f"📰 최신 업데이트: {meta_title.get('content', '').strip()}"
                        )

                    return f"📰 사이트가 업데이트되었습니다!\n🔗 {site_url}"
                else:
                    return (
                        f"⚠️ 사이트 접속에 실패했습니다. (상태코드: {response.status})"
                    )
    except Exception as e:
        logging.error(f"크롤링 중 오류 발생: {e}")
        return f"❌ 크롤링 중 오류가 발생했습니다: {str(e)}"


async def send_to_all_users(message: str):
    users = load_users()
    failed_users = []

    for user_id in users:
        try:
            await bot.send_message(user_id, message)
            logging.info(f"메시지 전송 성공: {user_id}")
        except Exception as e:
            logging.error(f"메시지 전송 실패 {user_id}: {e}")
            failed_users.append(user_id)

    # 실패한 사용자들을 목록에서 제거
    if failed_users:
        users = [user for user in users if user not in failed_users]
        save_users(users)
        logging.info(f"비활성 사용자 {len(failed_users)}명 제거됨")


@dp.message(Command("start"))
async def start_handler(message: Message):
    assert isinstance(message.from_user, User)
    user_id = message.from_user.id
    users = load_users()

    if user_id not in users:
        users.append(user_id)
        save_users(users)
        await message.reply(
            f"🎉 환영합니다! 북촌알리미 봇에 등록되었습니다.\n"
            f"매일 오전 10시에 {site_url} 의 최신 소식을 알려드릴게요!"
        )
    else:
        await message.reply(
            "이미 등록된 사용자입니다! 매일 오전 10시에 소식을 받으실 수 있습니다."
        )


@dp.message(Command("stop"))
async def stop_handler(message: Message):
    assert isinstance(message.from_user, User)
    user_id = message.from_user.id
    users = load_users()

    if user_id in users:
        users.remove(user_id)
        save_users(users)
        await message.reply("알림 서비스에서 해지되었습니다.")
    else:
        await message.reply("등록되지 않은 사용자입니다.")


@dp.message(Command("test"))
async def test_handler(message: Message):
    content = await crawl_website()
    await message.reply(f"🧪 테스트 크롤링 결과:\n\n{content}")


@dp.message(Command("users"))
async def users_handler(message: Message):
    users = load_users()
    await message.reply(f"현재 등록된 사용자 수: {len(users)}명")


async def daily_crawl_and_send():
    logging.info("일일 크롤링 및 전송 작업 시작")
    content = await crawl_website()
    await send_to_all_users(content)
    logging.info("일일 작업 완료")


async def main():
    # 스케줄러 시작
    from scheduler import start_scheduler_thread

    start_scheduler_thread()

    # 봇 시작
    logging.info("북촌알리미 봇이 시작되었습니다...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
