"""登录页面对象，封装登录操作和验证码破解逻辑。"""

from __future__ import annotations

import re
from typing import Optional
from playwright.sync_api import Page, Locator
from pages.base_page import BasePage


class LoginPage(BasePage):
    """登录页面对象。"""

    # 登录页 URL
    LOGIN_URL = "http://47.104.166.91:38080/main"

    def __init__(self, page: Page):
        """
        初始化登录页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, self.LOGIN_URL)

        # 元素定位器（根据实际页面结构调整）
        # 用户名输入框: placeholder="请输入账号"
        self._username_input: Locator = page.locator("input.el-input__inner").nth(0)
        # 密码输入框: placeholder="请输入密码"
        self._password_input: Locator = page.locator("input.el-input__inner").nth(1)
        # 验证码图片: base64 内嵌图片，定位第二个 img
        self._captcha_image: Locator = page.locator("img").nth(1)
        # 验证码输入框: placeholder="请输入验证码"
        self._captcha_input: Locator = page.locator("input.el-input__inner").nth(2)
        # 登录按钮: 文本 "登 录"
        self._login_button: Locator = page.locator("button.el-button").first

    def fill_username(self, username: str) -> None:
        """填写用户名。"""
        self._username_input.fill(username)

    def fill_password(self, password: str) -> None:
        """填写密码。"""
        self._password_input.fill(password)

    def fill_captcha(self, value: str) -> None:
        """填写验证码。"""
        self._captcha_input.fill(value)

    def _solve_captcha(self, max_retries: int = 5) -> str:
        """
        识别并计算验证码（私有方法）。

        实现步骤:
        1. 等待验证码图片可见
        2. 使用 locator.screenshot() 截图为字节流
        3. ddddocr 识别文本
        4. 正则提取数字和运算符，计算结果
        5. 若识别失败，刷新验证码重试

        Args:
            max_retries: 最大重试次数

        Returns:
            计算结果字符串

        Raises:
            ValueError: 多次重试后仍无法解析验证码时抛出
        """
        import ddddocr

        ocr = ddddocr.DdddOcr(show_ad=False)

        for attempt in range(max_retries):
            # 等待验证码图片加载
            self._captcha_image.wait_for(state="visible", timeout=10000)

            # 截图为内存字节流（设置超时避免字体加载阻塞）
            screenshot_bytes = self._captcha_image.screenshot(timeout=10000)

            # ddddocr 识别
            text = ocr.classification(screenshot_bytes)

            # 解析算术表达式: 提取数字和运算符
            # 支持格式: "7-6=", "7 + 6 =", "7×6=", "7x6=", "7*6=", "9-3="
            match = re.search(r'(\d+)\s*([\+\-\×xX\*÷/])\s*(\d+)', text)

            if match:
                a = int(match.group(1))
                op = match.group(2)
                b = int(match.group(3))

                if op in ['+', '＋']:
                    result = a + b
                elif op in ['-', '－']:
                    result = a - b
                elif op in ['×', 'x', 'X', '*']:
                    result = a * b
                elif op in ['÷', '/']:
                    result = a // b  # 整除
                else:
                    # 识别失败，刷新验证码重试
                    self._refresh_captcha()
                    continue

                return str(result)

            # 识别失败，刷新验证码重试
            self._refresh_captcha()

        raise ValueError(f"验证码识别失败，已重试 {max_retries} 次")

    def _refresh_captcha(self) -> None:
        """刷新验证码图片。"""
        # 点击验证码图片刷新
        self._captcha_image.click()
        # 等待新验证码加载
        self.page.wait_for_timeout(500)

    def solve_and_fill_captcha(self) -> str:
        """
        一键破解验证码（公开方法）。

        Returns:
            识别计算出的验证码结果
        """
        result = self._solve_captcha()
        self.fill_captcha(result)
        return result

    def click_login(self) -> None:
        """点击登录按钮。"""
        self._login_button.click()

    def login(self, username: str, password: str) -> None:
        """
        完整登录流程。

        Args:
            username: 用户名
            password: 密码
        """
        self.fill_username(username)
        self.fill_password(password)
        self.solve_and_fill_captcha()
        self.click_login()

    def is_login_successful(self, timeout: int = 10000) -> bool:
        """
        判断登录是否成功。

        检查 URL 是否变化到首页（/main/index）。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            登录是否成功
        """
        try:
            # 等待 URL 变化到首页
            self.page.wait_for_function(
                "window.location.href.includes('/main/index')",
                timeout=timeout
            )
            return True
        except Exception:
            return False

    def get_error_message(self) -> Optional[str]:
        """
        获取登录错误信息（如有）。

        Returns:
            错误信息文本，无错误返回 None
        """
        # 常见错误提示定位器
        error_locators = [
            self.page.locator(".el-message--error"),
            self.page.locator(".error-message"),
            self.page.locator("[class*='error']"),
        ]

        for locator in error_locators:
            if locator.is_visible(timeout=1000):
                return locator.text_content()

        return None
