from time import sleep

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from webdriver_manager.firefox import GeckoDriverManager


def get_driver() -> webdriver.Firefox:
    """
    Selenium WebDriver를 설정하고 반환합니다.
    기본 Firefox 브라우저를 사용합니다.
    """
    options = Options()
    # 헤드리스 모드는 주석 처리 (브라우저 창이 보임)
    options.add_argument("--headless")

    # Firefox 전용 설정
    options.set_preference("dom.webdriver.enabled", False)
    options.set_preference("useAutomationExtension", False)

    # GeckoDriver 자동 관리
    service = Service(GeckoDriverManager().install())
    driver = webdriver.Firefox(service=service, options=options)
    return driver


def fetch_with(driver: WebDriver):
    def fetch(url: str):
        driver.get(url)
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        sleep(3)
        return driver.page_source

    return fetch
