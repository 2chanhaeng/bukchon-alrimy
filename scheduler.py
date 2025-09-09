import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from bot import daily_crawl_and_send
from env import SCHEDULE_TIME

logging.basicConfig(level=logging.INFO)


async def async_job():
    """스케줄된 비동기 작업"""
    try:
        await daily_crawl_and_send()
        logging.info("스케줄된 작업이 성공적으로 완료되었습니다.")
    except Exception as e:
        logging.error(f"스케줄 실행 중 오류: {e}")


def setup_scheduler():
    """매일 SCHEDULE_TIME에 크롤링 및 메시지 전송 스케줄 설정"""
    scheduler = AsyncIOScheduler()

    hour, minute = map(int, SCHEDULE_TIME.split(":"))

    # 매일 지정된 시간에 실행되도록 스케줄 추가
    scheduler.add_job(
        async_job,
        CronTrigger(hour=hour, minute=minute),
        id="daily_crawl",
        name="매일 북촌 알리미 크롤링",
    )

    logging.info(f"스케줄러가 설정되었습니다. 매일 {SCHEDULE_TIME}에 실행됩니다.")
    return scheduler


async def start_scheduler():
    """비동기 스케줄러 시작"""
    try:
        scheduler = setup_scheduler()
        scheduler.start()
        logging.info("APScheduler가 시작되었습니다.")
    except KeyboardInterrupt:
        logging.info("스케줄러를 종료합니다.")
        scheduler.shutdown()


if __name__ == "__main__":
    # 스케줄러만 실행 (테스트용)
    asyncio.run(start_scheduler())
