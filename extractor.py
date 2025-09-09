"""
웹사이트 데이터 추출 모듈

다양한 웹사이트 구조에 맞춰 데이터를 추출하는 기능을 제공합니다.
CSR(Client-Side Rendering) 사이트도 지원합니다.
"""

import asyncio
import logging

from bs4 import BeautifulSoup, Tag

from driver import fetch_with, get_driver
from env import END_KEYWORD, KEYWORD, START_KEYWORD
from utils import (
    NotFoundTodayData,
    extract_images,
    find_href_include,
    find_index,
    flatten,
    get_today,
)


async def crawl_website(url: str) -> list[str]:
    try:

        loop = asyncio.get_event_loop()

        def run_selenium_crawl() -> list[str]:
            return get_today_post(url)

        # 스레드 풀에서 실행하여 블로킹 방지
        extracted_data = await loop.run_in_executor(None, run_selenium_crawl)

        # 추출된 데이터를 메시지 형태로 포맷팅
        return extracted_data

    except Exception as e:
        logging.error(f"크롤링 중 오류 발생: {e}")
        return [f"❌ 크롤링 중 오류가 발생했습니다: {str(e)}"]


def get_today_post(url: str) -> list[str]:
    with get_driver() as driver:
        fetch = fetch_with(driver)
        href = find_today_href(fetch(url))
        if not href:
            raise NotFoundTodayData("글을 찾을 수 없습니다.")
        today_data = extract_today_data(fetch(href))
        return today_data


def find_index_env(divs: list[Tag], keyword: str):
    return find_index(divs, lambda div: keyword in div.get_text())


def extract_today_data(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    divs = [div for div in soup.select("div.se-component")]
    start_index = find_index_env(divs, START_KEYWORD)
    end_index = find_index_env(divs, END_KEYWORD)
    to_extract = divs[start_index:end_index]
    data = flatten(
        (
            extract_images(div)
            if div.find_all("img")
            else div.get_text().strip().strip("\u200b")
        )
        for div in to_extract
    )
    return list(data)


def find_today_href(html: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    href = find_href_include(soup, f"{KEYWORD} {get_today()}")
    return href
