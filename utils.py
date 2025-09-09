from datetime import datetime
from typing import Callable, Generator, Iterable, Iterator

from bs4 import BeautifulSoup, Tag


def is_iter(obj: object) -> bool:
    return not isinstance(obj, str) and (
        isinstance(obj, Iterable) or isinstance(obj, Iterator)
    )


def flatten[T](lst: Iterable[T] | Iterator[T]) -> Generator[T]:
    if not is_iter(lst):
        yield lst
        return
    for item in lst:
        if not isinstance(item, str) and (
            isinstance(item, Iterable) or isinstance(item, Iterator)
        ):
            yield from flatten(item)
        else:
            yield item


def find_index[T](divs: Iterable[T] | Iterator[T], key: Callable[[T], bool]) -> int:
    for i, div in enumerate(divs):
        if key(div):
            return i
    return -1


def extract_images(div: Tag) -> Generator[str]:
    for img in div.find_all("img"):
        yield img["src"].replace("w80_blur", "w800")


def find_div_include(soup: BeautifulSoup, keyword: str) -> Tag | None:
    for div in soup.select("div.se-component"):
        if keyword in div.get_text():
            return div
    return None


def find_href_include(soup: BeautifulSoup, keyword: str) -> str | None:
    for a in soup.find_all("a", href=True):
        if keyword in a.text:
            return a["href"]
    return None


def get_today() -> str:
    return datetime.now().strftime("%y년%m월%d일")


class NotFoundTodayData(Exception):
    """오늘의 데이터를 찾을 수 없을 때 발생하는 예외"""

    pass
