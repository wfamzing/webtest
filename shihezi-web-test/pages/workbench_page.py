"""工作台页面对象，封装工作台页面的操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator
from pages.base_page import BasePage


class WorkbenchPage(BasePage):
    """工作台页面对象。"""

    # 工作台首页 URL（登录成功后的默认页面）
    WORKBENCH_URL = "http://47.104.166.91:38080/main/index"

    def __init__(self, page: Page):
        """
        初始化工作台页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, self.WORKBENCH_URL)

        # 元素定位器
        # 左上角"驾驶舱"入口按钮
        self._cockpit_entry: Locator = page.get_by_text("驾驶舱").first

    def navigate_to_workbench(self) -> None:
        """
        导航到工作台首页。

        使用 domcontentloaded 状态，避免 networkidle 超时。
        """
        self.goto()
        self.wait_for_load(state="domcontentloaded")

    def click_cockpit_entry(self) -> Page:
        """
        点击"驾驶舱"入口，捕获新标签页并自动截图。

        如果点击触发新标签页，使用 context.wait_for_event('page') 捕获
        并返回新页面的 Page 对象；否则返回当前 Page。

        捕获新页面后，强制执行全屏截图并命名为"新页面加载成功 - 驾驶舱"。

        Returns:
            目标页面的 Page 实例

        Raises:
            TimeoutError: 等待新页面超时时抛出
        """
        # 等待按钮可见
        self._cockpit_entry.wait_for(state="visible", timeout=10000)

        # 记录点击前 URL
        url_before = self.page.url

        # 尝试捕获新标签页事件
        with self.page.context.expect_page(timeout=30000) as page_info:
            self._cockpit_entry.click()

        # 返回新页面或当前页面
        new_page = page_info.value
        if new_page:
            new_page.wait_for_load_state("load", timeout=30000)
            # 强制截图：新页面加载成功
            self.take_allure_screenshot("新页面加载成功 - 驾驶舱", page=new_page)
            return new_page

        # 如果没有新标签页，检查 URL 是否变化
        self.page.wait_for_timeout(500)
        if self.page.url != url_before:
            self.take_allure_screenshot("页面跳转成功")

        return self.page

    def is_cockpit_entry_visible(self, timeout: int = 5000) -> bool:
        """
        检查"驾驶舱"入口是否可见。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            入口是否可见
        """
        try:
            self._cockpit_entry.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False
