import requests

from alinvest import http


def test_captcha_page_is_treated_as_blocked():
    page = requests.Response()
    page.status_code, page.encoding = 200, "utf-8"
    page._content = "<html>تأیید کاربر — کد امنیتی</html>".encode()
    assert http._looks_like_block_page(page)
