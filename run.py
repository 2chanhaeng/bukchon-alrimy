#!/usr/bin/env python3
"""
북촌알리미 텔레그램 봇 실행 스크립트
매일 오전 10시에 SITE_URL을 크롤링하여 등록된 사용자들에게 메시지를 전송합니다.

사용법:
1. .env 파일에 BOT_API_TOKEN과 SITE_URL을 설정하세요
2. python run.py 명령으로 봇을 실행하세요

명령어:
/start - 봇 구독 시작
/stop - 봇 구독 해지
/test - 크롤링 테스트
/users - 등록된 사용자 수 확인
"""

import asyncio
import os
import sys

from bot import main

# 현재 디렉토리를 Python path에 추가


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    print("=" * 50)
    print("🤖 북촌알리미 텔레그램 봇을 시작합니다...")
    print("📅 매일 오전 10시에 자동으로 크롤링 및 메시지 전송")
    print("⚡ 봇을 중단하려면 Ctrl+C를 누르세요")
    print("=" * 50)

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 봇이 중단되었습니다.")
    except Exception as e:
        print(f"❌ 오류가 발생했습니다: {e}")
        sys.exit(1)
