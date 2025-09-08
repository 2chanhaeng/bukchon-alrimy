#!/usr/bin/env python3
"""
북촌알리미 텔레그램 봇 실행 스크립트
매일 오전 10시에 SITE_URL을 크롤링하여 등록된 사용자들에게 메시지를 전송합니다.

사용법:
1. .env 파일에 BOT_API_TOKEN과 SITE_URL을 설정하세요
2. python run.py 명령으로 봇을 실행하세요
3. python run.py --watch 명령으로 파일 변경 시 자동 재시작

명령어:
/start - 봇 구독 시작
/stop - 봇 구독 해지
/test - 크롤링 테스트
/users - 등록된 사용자 수 확인
"""

import argparse
import asyncio
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

# 현재 디렉토리를 Python path에 추가
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class BotRestartHandler(FileSystemEventHandler):
    def __init__(self, script_path):
        self.script_path = script_path
        self.process = None
        self.last_restart = 0

    def start_bot(self):
        if self.process:
            self.process.terminate()
            self.process.wait()

        # 콘솔 클리어
        os.system("cls" if os.name == "nt" else "clear")

        print("=" * 60)
        print("🤖 북촌알리미 텔레그램 봇 (파일 감시 모드)")
        print("📅 매일 오전 10시에 자동으로 크롤링 및 메시지 전송")
        print("👁️  Python 파일 변경 시 자동 재시작")
        print("⚡ 봇을 중단하려면 Ctrl+C를 누르세요")
        print("🔍 디버깅: 'd' 입력 시 즉시 크롤링, 'h' 입력 시 도움말")
        print("=" * 60)
        print(f"🔄 봇을 재시작합니다... ({time.strftime('%H:%M:%S')})")

        self.process = subprocess.Popen([sys.executable, self.script_path])
        self.last_restart = time.time()

    def on_modified(self, event):
        if event.is_directory:
            return

        # Python 파일만 감지
        if not event.src_path.endswith(".py"):
            return

        # 너무 빠른 연속 재시작 방지 (2초 간격)
        if time.time() - self.last_restart < 2:
            return

        print(f"📝 파일 변경 감지: {event.src_path}")
        self.start_bot()

    def cleanup(self):
        if self.process:
            self.process.terminate()
            self.process.wait()


def debug_input_handler_for_watch():
    """Watch 모드용 디버그 키보드 입력 처리"""
    try:
        while True:
            user_input = input().strip().lower()
            if user_input == "d":
                print("🔍 즉시 크롤링 및 메시지 전송을 시작합니다...")
                # 비동기 함수 실행을 위한 새로운 이벤트 루프
                import asyncio

                from bot import daily_crawl_and_send

                def run_debug_crawl():
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        loop.run_until_complete(daily_crawl_and_send())
                        print("✅ 디버그 크롤링 완료!")
                    except Exception as e:
                        print(f"❌ 디버그 크롤링 중 오류: {e}")
                    finally:
                        loop.close()

                # 별도 스레드에서 실행하여 메인 루프 방해하지 않음
                debug_thread = threading.Thread(target=run_debug_crawl, daemon=True)
                debug_thread.start()

            elif user_input == "help" or user_input == "h":
                print("\n📋 디버그 명령어:")
                print("  d     - 즉시 크롤링 및 메시지 전송")
                print("  h     - 도움말 표시")
                print("  quit  - 봇 종료")
                print()
            elif user_input == "quit" or user_input == "q":
                print("🛑 봇을 종료합니다...")
                os._exit(0)
    except EOFError:
        pass  # 입력이 없을 때 무시
    except KeyboardInterrupt:
        pass  # Ctrl+C 시 무시


def run_with_watch():
    """파일 변경 감지와 함께 봇 실행"""
    script_dir = Path(__file__).parent
    script_path = str(Path(__file__).parent / "bot.py")

    # 디버그 입력 핸들러를 별도 스레드에서 실행
    debug_thread = threading.Thread(target=debug_input_handler_for_watch, daemon=True)
    debug_thread.start()

    handler = BotRestartHandler(script_path)
    observer = Observer()
    observer.schedule(handler, str(script_dir), recursive=False)

    try:
        observer.start()
        handler.start_bot()

        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 파일 감시를 중단합니다...")
        observer.stop()
        handler.cleanup()

    observer.join()


def debug_input_handler():
    """디버그 키보드 입력 처리"""
    try:
        while True:
            user_input = input().strip().lower()
            if user_input == "d":
                print("🔍 즉시 크롤링 및 메시지 전송을 시작합니다...")
                # 비동기 함수 실행을 위한 새로운 이벤트 루프
                import asyncio

                from bot import daily_crawl_and_send

                def run_debug_crawl():
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        loop.run_until_complete(daily_crawl_and_send())
                        print("✅ 디버그 크롤링 완료!")
                    except Exception as e:
                        print(f"❌ 디버그 크롤링 중 오류: {e}")
                    finally:
                        loop.close()

                # 별도 스레드에서 실행하여 메인 루프 방해하지 않음
                debug_thread = threading.Thread(target=run_debug_crawl, daemon=True)
                debug_thread.start()

            elif user_input == "help" or user_input == "h":
                print("\n📋 디버그 명령어:")
                print("  d     - 즉시 크롤링 및 메시지 전송")
                print("  h     - 도움말 표시")
                print("  quit  - 봇 종료")
                print()
            elif user_input == "quit" or user_input == "q":
                print("🛑 봇을 종료합니다...")
                os._exit(0)
    except EOFError:
        pass  # 입력이 없을 때 무시
    except KeyboardInterrupt:
        pass  # Ctrl+C 시 무시


def run_normal():
    """일반 모드로 봇 실행"""
    from bot import main

    print("=" * 50)
    print("🤖 북촌알리미 텔레그램 봇을 시작합니다...")
    print("📅 매일 오전 10시에 자동으로 크롤링 및 메시지 전송")
    print("⚡ 봇을 중단하려면 Ctrl+C를 누르세요")
    print("🔍 디버깅: 'd' 입력 시 즉시 크롤링, 'h' 입력 시 도움말")
    print("=" * 50)

    # 디버그 입력 핸들러를 별도 스레드에서 실행
    debug_thread = threading.Thread(target=debug_input_handler, daemon=True)
    debug_thread.start()

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 봇이 중단되었습니다.")
    except Exception as e:
        print(f"❌ 오류가 발생했습니다: {e}")
        sys.exit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="북촌알리미 텔레그램 봇")
    parser.add_argument("--watch", action="store_true", help="파일 변경 시 자동 재시작")

    args = parser.parse_args()

    if args.watch:
        run_with_watch()
    else:
        run_normal()
