import os

from dotenv import load_dotenv

load_dotenv()


def get_env(key: str) -> str:
    value = os.getenv(key)
    assert isinstance(value, str), f"환경 변수 {key}가 설정되지 않았습니다."
    return value


BOT_TOKEN = get_env("BOT_API_TOKEN")
SITE_URL = get_env("SITE_URL")
SCHEDULE_TIME = get_env("SCHEDULE_TIME")
KEYWORD = get_env("KEYWORD")
START_KEYWORD = get_env("START_KEYWORD")
END_KEYWORD = get_env("END_KEYWORD")
