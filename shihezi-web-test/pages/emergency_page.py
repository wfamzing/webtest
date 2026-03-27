"""应急调度大屏页面对象，封装应急调度大屏的操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class EmergencyPage(BasePage):
    """应急调度大屏页面对象。"""

    # 应急调度大屏直达 URL
    DIRECT_URL = "http://47.104.166.91:38080/dashboard/overall/emergency/index"

    # 页面特征文本
    PAGE_TITLE_TEXT = "应急调度"

    # 应急资源列表
    RESOURCE_LIST = [
        "应急预案",
        "应急专家",
        "救援队伍",
        "应急人员",
        "物资储备点",
        "应急车辆",
    ]

    def __init__(self, page: Page):
        """
        初始化应急调度大屏页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, base_url=self.DIRECT_URL)

        # 弹窗定位器
        self._dialog: Locator = page.locator(".el-dialog, [class*='popup'], [class*='modal']").first

        # 弹窗标题定位器
        self._dialog_title: Locator = page.locator(".el-dialog__title, [class*='dialog'] [class*='title']").first

        # 弹窗关闭按钮定位器
        self._dialog_close_btn: Locator = page.locator(".el-dialog__headerbtn, [class*='dialog'] [class*='close']").first

    @allure.step("直飞应急调度大屏")
    def Maps(self, timeout: int = 120000) -> None:
        """
        直飞应急调度大屏页面。

        使用直达 URL 空降大屏，省略前置 UI 点击流程。

        Args:
            timeout: 导航超时时间（毫秒）
        """
        self.page.goto(self.DIRECT_URL, timeout=timeout, wait_until="domcontentloaded")
        # 等待页面稳定
        self.wait_for_page_ready(timeout=30000)

    def wait_for_page_ready(self, timeout: int = 30000) -> None:
        """
        等待应急调度大屏页面完全渲染。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待应急调度大屏页面渲染"):
            # 等待页面基本加载
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

            # 尝试等待网络空闲
            try:
                self.page.wait_for_load_state("networkidle", timeout=timeout)
            except Exception:
                pass

            # 等待所有 frame 加载
            for frame in self.page.frames:
                try:
                    frame.wait_for_load_state("domcontentloaded", timeout=15000)
                except Exception:
                    pass

            # 截图记录初始状态
            self.take_allure_screenshot("应急调度大屏-初始状态")

    @allure.step("点击资源项: {resource_name}")
    def click_resource_item(self, resource_name: str, timeout: int = 15000) -> None:
        """
        点击指定的应急资源项，触发对应的列表弹窗。

        使用多策略定位，支持 iframe 穿透。

        Args:
            resource_name: 资源名称（如'应急预案'、'应急专家'等）
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击资源项
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 策略1: 在主页面查找包含资源名称的可点击元素
        try:
            locator = self.page.get_by_text(resource_name, exact=False).first
            if locator.is_visible(timeout=5000):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
                self.take_allure_screenshot(f"点击'{resource_name}'后页面状态")
        except Exception:
            pass

        # 策略2: 遍历所有 iframe 查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.get_by_text(resource_name, exact=False).first
                    if locator.is_visible(timeout=3000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        self.take_allure_screenshot(f"点击'{resource_name}'后页面状态(iframe)")
                        break
                except Exception:
                    continue

        # 策略3: 使用 frame_locator 穿透
        if not found_and_clicked:
            try:
                locator = self.page.frame_locator("iframe").get_by_text(resource_name, exact=False).first
                expect(locator).to_be_visible(timeout=timeout)
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
                self.take_allure_screenshot(f"点击'{resource_name}'后页面状态(frame_locator)")
            except Exception:
                pass

        # 策略4: 查找包含资源名称的按钮或链接
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 查找按钮、链接或可点击区域
                    locator = frame.locator(f"button:has-text('{resource_name}'), a:has-text('{resource_name}'), [class*='btn']:has-text('{resource_name}')").first
                    if locator.is_visible(timeout=3000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        self.take_allure_screenshot(f"点击'{resource_name}'按钮后状态")
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot(f"未找到'{resource_name}'资源项")
            raise TimeoutError(f"在所有 frame 中都未找到'{resource_name}'资源项")

        # 等待弹窗出现
        self._wait_for_dialog_visible(timeout=timeout)

        # 巡检 UI 错误
        self.check_ui_errors()

    def _wait_for_dialog_visible(self, timeout: int = 10000) -> None:
        """
        等待弹窗可见。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待弹窗出现"):
            # 策略1: 主页面弹窗
            try:
                expect(self._dialog).to_be_visible(timeout=timeout)
                return
            except AssertionError:
                pass

            # 策略2: iframe 内弹窗
            for frame in self.page.frames:
                try:
                    dialog_locator = frame.locator(".el-dialog, [class*='popup'], [class*='modal']").first
                    expect(dialog_locator).to_be_visible(timeout=5000)
                    return
                except AssertionError:
                    continue

            # 策略3: 使用 frame_locator
            try:
                dialog_locator = self.page.frame_locator("iframe").locator(".el-dialog").first
                expect(dialog_locator).to_be_visible(timeout=5000)
            except AssertionError:
                pass

    @allure.step("获取弹窗标题")
    def get_popup_title(self, timeout: int = 5000) -> str:
        """
        获取弹窗左上角的标题文本。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗标题文本

        Raises:
            AssertionError: 无法获取弹窗标题
        """
        title = ""

        # 策略1: 主页面 .el-dialog__title
        try:
            title_locator = self.page.locator(".el-dialog__title").first
            if title_locator.is_visible(timeout=timeout):
                title = title_locator.text_content(timeout=timeout) or ""
                if title.strip():
                    return title.strip()
        except Exception:
            pass

        # 策略2: 主页面弹窗内任意标题元素
        try:
            title_locator = self.page.locator(".el-dialog .el-dialog__header span, .el-dialog [class*='title']").first
            if title_locator.is_visible(timeout=timeout):
                title = title_locator.text_content(timeout=timeout) or ""
                if title.strip():
                    return title.strip()
        except Exception:
            pass

        # 策略3: iframe 内弹窗标题
        for frame in self.page.frames:
            try:
                title_locator = frame.locator(".el-dialog__title, [class*='dialog'] [class*='title']").first
                if title_locator.is_visible(timeout=3000):
                    title = title_locator.text_content(timeout=3000) or ""
                    if title.strip():
                        return title.strip()
            except Exception:
                continue

        # 策略4: 使用 frame_locator
        try:
            title_locator = self.page.frame_locator("iframe").locator(".el-dialog__title").first
            title = title_locator.text_content(timeout=timeout) or ""
            if title.strip():
                return title.strip()
        except Exception:
            pass

        # 如果仍未找到，截图记录并返回空字符串
        self.take_allure_screenshot("获取弹窗标题失败时的状态")
        return title.strip()

    @allure.step("关闭弹窗")
    def close_popup(self, timeout: int = 10000) -> None:
        """
        关闭弹窗。

        定位弹窗右上角的关闭按钮并点击关闭。
        关闭后等待弹窗在 DOM 中不可见。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法关闭弹窗
        """
        closed = False

        # 策略1: 点击主页面的 .el-dialog__headerbtn
        try:
            close_btn = self.page.locator(".el-dialog__headerbtn").first
            if close_btn.is_visible(timeout=3000):
                close_btn.click(force=True, timeout=timeout)
                closed = True
        except Exception:
            pass

        # 策略2: 点击通用关闭按钮
        if not closed:
            try:
                close_btn = self.page.locator("[class*='dialog'] [class*='close'], [class*='popup'] [class*='close']").first
                if close_btn.is_visible(timeout=3000):
                    close_btn.click(force=True, timeout=timeout)
                    closed = True
            except Exception:
                pass

        # 策略3: iframe 内关闭按钮
        if not closed:
            for frame in self.page.frames:
                try:
                    close_btn = frame.locator(".el-dialog__headerbtn, [class*='close']").first
                    if close_btn.is_visible(timeout=3000):
                        close_btn.click(force=True, timeout=timeout)
                        closed = True
                        break
                except Exception:
                    continue

        # 策略4: 使用 frame_locator
        if not closed:
            try:
                close_btn = self.page.frame_locator("iframe").locator(".el-dialog__headerbtn").first
                close_btn.click(force=True, timeout=timeout)
                closed = True
            except Exception:
                pass

        # 策略5: 按 ESC 键关闭
        if not closed:
            self.page.keyboard.press("Escape")
            closed = True

        # 等待弹窗消失
        self._wait_for_dialog_hidden(timeout=timeout)

        # 截图记录关闭后状态
        self.take_allure_screenshot("弹窗关闭后状态")

    def _wait_for_dialog_hidden(self, timeout: int = 10000) -> None:
        """
        等待弹窗隐藏。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待弹窗关闭"):
            # 策略1: 主页面弹窗
            try:
                expect(self._dialog).to_be_hidden(timeout=timeout)
                return
            except AssertionError:
                pass

            # 策略2: iframe 内弹窗
            for frame in self.page.frames:
                try:
                    dialog_locator = frame.locator(".el-dialog, [class*='popup'], [class*='modal']").first
                    expect(dialog_locator).to_be_hidden(timeout=5000)
                    return
                except AssertionError:
                    continue

            # 策略3: 检查弹窗数量
            try:
                count = self.page.locator(".el-dialog:visible").count()
                if count == 0:
                    return
            except Exception:
                pass

    def is_popup_visible(self, timeout: int = 5000) -> bool:
        """
        判断弹窗是否可见。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗是否可见
        """
        try:
            expect(self._dialog).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            return False

    def is_popup_hidden(self, timeout: int = 5000) -> bool:
        """
        判断弹窗是否隐藏。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗是否隐藏
        """
        try:
            expect(self._dialog).to_be_hidden(timeout=timeout)
            return True
        except AssertionError:
            return False
