import asyncio
import logging
import threading
import time

import schedule

from bot import daily_crawl_and_send

logging.basicConfig(level=logging.INFO)


def run_async_job():
    """동기 스케줄러에서 비동기 함수 실행을 위한 래퍼"""
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(daily_crawl_and_send())
        loop.close()
    except Exception as e:
        logging.error(f"스케줄 실행 중 오류: {e}")


def setup_scheduler():
    """매일 오전 10시에 크롤링 및 메시지 전송 스케줄 설정"""
    schedule.every().day.at("10:00").do(run_async_job)
    logging.info("스케줄러가 설정되었습니다. 매일 오전 10시에 실행됩니다.")

    while True:
        schedule.run_pending()
        time.sleep(60)  # 1분마다 체크


def start_scheduler_thread():
    """스케줄러를 별도 스레드에서 실행"""
    scheduler_thread = threading.Thread(target=setup_scheduler, daemon=True)
    scheduler_thread.start()
    logging.info("스케줄러 스레드가 시작되었습니다.")


if __name__ == "__main__":
    # 스케줄러만 실행 (테스트용)
    setup_scheduler()
