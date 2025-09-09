import json
import os

from env import SITE_URL
from extractor import crawl_website
from utils import NotFoundTodayData, get_today

if not os.path.exists("cache"):
    os.makedirs("cache")

TODAY_DATA = f"cache/{get_today()}.json"
USERS_FILE = "cache/users.json"


async def load_cache() -> list[str]:
    try:
        with open(TODAY_DATA, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        try:
            await refresh_cache()
            with open(TODAY_DATA, "r", encoding="utf-8") as f:
                return json.load(f)
        except NotFoundTodayData as e:
            raise e
        except Exception:
            return ["❌ 오늘의 데이터를 불러오는 중 오류가 발생했습니다."]


def save_cache(data: list[str]):
    with open(TODAY_DATA, "w", encoding="utf-8") as f:
        json.dump(data, f)


async def refresh_cache():
    save_cache(await crawl_website(SITE_URL))


def load_users() -> list[int]:
    try:
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        with open(USERS_FILE, "w") as f:
            json.dump([], f)
        return []


def save_users(users: list[int]):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f)
