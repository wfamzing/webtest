"""运行监测大屏页面对象，封装运行监测大屏的操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class MonitorPage(BasePage):
    """运行监测大屏页面对象。"""

    # 运行监测大屏直达 URL
    DIRECT_URL = "http://47.104.166.91:38080/dashboard/overall/monitor/index"

    # 页面特征文本
    PAGE_TITLE_TEXT = "运行监测"

    # 核心特征元素
    FEATURE_ELEMENTS = [
        "未处置报警",
        "运行状态",
        "监测设备",
    ]

    def __init__(self, page: Page):
        """
        初始化运行监测大屏页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, base_url=self.DIRECT_URL)

        # 页面标题定位器
        self._page_title: Locator = page.get_by_text(self.PAGE_TITLE_TEXT).first

        # 未处置报警按钮
        self._unhandled_alarm_button: Locator = page.locator("text=未处置报警").first

        # 报警列表弹窗
        self._alarm_list_popup: Locator = page.locator("[class*='popup'], [class*='dialog'], [class*='panel']").first

        # 列表中的定位按钮
        self._locate_button: Locator = page.locator("text=定位").first

        # 详情弹窗
        self._detail_popup: Locator = page.locator(".el-dialog, [class*='popup'][class*='content'], [class*='infoWindow']").first

        # 详情弹窗标题
        self._detail_title: Locator = page.locator("text=报警详情").first

        # 查看详情按钮
        self._view_details_button: Locator = page.locator("text=查看详情").first

    def navigate(self, timeout: int = 120000) -> None:
        """
        直飞运行监测大屏页面。

        Args:
            timeout: 导航超时时间（毫秒）
        """
        with allure.step("直飞运行监测大屏"):
            self.page.goto(self.DIRECT_URL, timeout=timeout, wait_until="domcontentloaded")

    def wait_for_dashboard_ready(self, timeout: int = 30000) -> None:
        """
        双重防穿透策略等待运行监测大屏完全渲染。

        Args:
            timeout: 单个元素等待超时时间（毫秒）
        """
        # 等待页面基本加载完成
        self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

        # 双重防穿透策略1: 等待网络空闲
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            pass

        # 等待所有 frame 加载完成
        for frame in self.page.frames:
            try:
                frame.wait_for_load_state("domcontentloaded", timeout=15000)
            except Exception:
                pass

        # 双重防穿透策略2: 验证核心特征元素可见
        found_any = False

        for text in self.FEATURE_ELEMENTS:
            with allure.step(f"等待'{text}'可见"):
                found = False

                # 策略1: 在主页面查找
                try:
                    locator = self.page.get_by_text(text, exact=False).first
                    expect(locator).to_be_visible(timeout=timeout)
                    found = True
                    found_any = True
                except AssertionError:
                    pass

                # 策略2: 在所有 frame 中查找
                if not found:
                    for frame in self.page.frames:
                        try:
                            frame_locator = frame.get_by_text(text, exact=False).first
                            expect(frame_locator).to_be_visible(timeout=5000)
                            found = True
                            found_any = True
                            break
                        except AssertionError:
                            continue

        if not found_any:
            self.take_allure_screenshot("未找到运行监测页面特征元素时的状态")

    def click_unhandled_alarm(self, timeout: int = 15000) -> None:
        """
        点击『未处置报警』按钮，打开报警列表弹窗。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击未处置报警按钮
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
            self.page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass

        # 等待所有 frame 加载完成
        for frame in self.page.frames:
            try:
                frame.wait_for_load_state("domcontentloaded", timeout=10000)
            except Exception:
                pass

        # 截图记录当前页面状态
        self.take_allure_screenshot("运行监测大屏-准备点击未处置报警")

        # 策略1: 查找包含"未处置报警"文本的元素
        for frame in self.page.frames:
            try:
                locator = frame.locator("text=未处置报警").first
                if locator.is_visible(timeout=5000):
                    with allure.step("点击『未处置报警』按钮"):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                    break
            except Exception:
                continue

        # 策略2: 在主页面查找
        if not found_and_clicked:
            try:
                locator = self.page.locator("text=未处置报警").first
                expect(locator).to_be_visible(timeout=timeout)
                with allure.step("点击『未处置报警』按钮"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略3: 使用 frame_locator 穿透 iframe
        if not found_and_clicked:
            try:
                locator = self.page.frame_locator("iframe").locator("text=未处置报警").first
                expect(locator).to_be_visible(timeout=timeout)
                with allure.step("点击『未处置报警』按钮"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略4: 查找左侧面板中的统计项
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 查找包含数字的统计项
                    locator = frame.locator("[class*='item'], [class*='stat'], [class*='count']").first
                    if locator.is_visible(timeout=3000):
                        text = locator.text_content() or ""
                        if "未处置" in text or "报警" in text:
                            with allure.step("点击未处置报警统计项"):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到未处置报警按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到『未处置报警』按钮")

        # UI 错误巡检
        self.check_ui_errors()

        # 动态等待弹窗出现
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='dialog'], [class*='modal'], [class*='panel']").first
            expect(popup_locator).to_be_visible(timeout=5000)
        except Exception:
            pass

    def click_locate_in_list(self, timeout: int = 15000) -> None:
        """
        在弹出的列表中点击『定位』按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到定位按钮
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
            self.page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            pass

        # 等待所有 frame 加载完成
        for frame in self.page.frames:
            try:
                frame.wait_for_load_state("domcontentloaded", timeout=10000)
            except Exception:
                pass

        # 截图记录当前状态
        self.take_allure_screenshot("报警列表弹窗-准备点击定位")

        # 策略1: 使用 frame_locator 穿透 iframe
        try:
            locator = self.page.frame_locator("iframe").locator("text=定位").first
            expect(locator).to_be_visible(timeout=timeout)
            with allure.step("点击列表中的『定位』按钮"):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 遍历所有 frame 查找定位按钮
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=定位").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击列表中的『定位』按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略3: 在主页面查找
        if not found_and_clicked:
            try:
                locator = self.page.locator("text=定位").first
                expect(locator).to_be_visible(timeout=timeout)
                with allure.step("点击列表中的『定位』按钮"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略4: 查找表格行中的可点击按钮
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    rows = frame.locator("tr, [class*='row'], [class*='item']").all()
                    for row in rows[:5]:
                        try:
                            if row.is_visible(timeout=1000):
                                buttons = row.locator("button, a, span.label, [class*='btn'], [class*='link']").all()
                                for btn in buttons:
                                    try:
                                        if btn.is_visible(timeout=500):
                                            text = btn.text_content() or ""
                                            if "定位" in text:
                                                with allure.step("点击列表中的定位按钮"):
                                                    btn.click(force=True, timeout=timeout)
                                                    found_and_clicked = True
                                                    break
                                    except Exception:
                                        continue
                                if found_and_clicked:
                                    break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到定位按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到报警列表中的『定位』按钮")

        # UI 错误巡检
        self.check_ui_errors()

    def click_map_marker(self, timeout: int = 15000) -> None:
        """
        点击地图上出现的打点元素，触发报警信息弹窗。

        使用矩阵式扫射点击（Grid Click）绕过 3D 坐标偏移问题。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法点击地图打点或弹窗未出现
        """
        found_and_clicked = False

        # 等待地图 FlyTo 动画完成
        self.page.wait_for_timeout(1500)

        # 定义偏移矩阵：中心点及周围多个位置
        offsets = [(0, 0), (0, -20), (0, -40), (0, 20), (-20, -20), (20, -20), (-20, 0), (20, 0)]

        # 报警信息弹窗定位器
        popup_locator = self.page.locator("[class*='popup'], .el-dialog, [class*='infoWindow']").first

        # 策略1: 对 iframe 内的 canvas 元素使用矩阵扫射点击
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=timeout)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

                with allure.step("矩阵式扫射点击 canvas 中心区域"):
                    for dx, dy in offsets:
                        x = center_x + dx
                        y = center_y + dy
                        self.page.mouse.click(x, y, delay=200)
                        self.page.wait_for_timeout(500)
                        if popup_locator.is_visible():
                            found_and_clicked = True
                            break
        except Exception:
            pass

        # 策略2: 在主页面查找 canvas 并使用矩阵扫射点击
        if not found_and_clicked:
            try:
                canvas = self.page.locator("canvas").first
                expect(canvas).to_be_visible(timeout=timeout)
                box = canvas.bounding_box()
                if box:
                    center_x = box['x'] + box['width'] / 2
                    center_y = box['y'] + box['height'] / 2

                    with allure.step("矩阵式扫射点击主页 canvas 中心区域"):
                        for dx, dy in offsets:
                            x = center_x + dx
                            y = center_y + dy
                            self.page.mouse.click(x, y, delay=200)
                            self.page.wait_for_timeout(500)
                            if popup_locator.is_visible():
                                found_and_clicked = True
                                break
            except Exception:
                pass

        # 策略3: 遍历所有 iframe 中的 canvas
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    canvas = frame.locator("canvas").first
                    if canvas.is_visible(timeout=3000):
                        box = canvas.bounding_box()
                        if box:
                            center_x = box['x'] + box['width'] / 2
                            center_y = box['y'] + box['height'] / 2

                            with allure.step("矩阵式扫射点击 frame canvas 中心区域"):
                                for dx, dy in offsets:
                                    x = center_x + dx
                                    y = center_y + dy
                                    self.page.mouse.click(x, y, delay=200)
                                    self.page.wait_for_timeout(500)
                                    if popup_locator.is_visible():
                                        found_and_clicked = True
                                        break
                            if found_and_clicked:
                                break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("矩阵扫射点击后报警信息弹窗仍未出现")
            raise TimeoutError("矩阵扫射点击后报警信息弹窗仍未出现")

        # UI 错误巡检
        self.check_ui_errors()

    def click_view_details(self, timeout: int = 15000) -> None:
        """
        在报警信息弹窗中点击『查看详情』按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到查看详情按钮
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 截图记录当前状态
        self.take_allure_screenshot("报警信息弹窗-准备点击查看详情")

        # 策略1: 在主页面查找查看详情按钮
        try:
            locator = self.page.locator("text=查看详情").first
            expect(locator).to_be_visible(timeout=timeout)
            with allure.step("点击『查看详情』按钮"):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 使用 frame_locator 穿透 iframe
        if not found_and_clicked:
            try:
                locator = self.page.frame_locator("iframe").locator("text=查看详情").first
                expect(locator).to_be_visible(timeout=timeout)
                with allure.step("点击『查看详情』按钮"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略3: 遍历所有 frame 查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=查看详情").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击『查看详情』按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略4: 查找弹窗内的按钮
        if not found_and_clicked:
            try:
                # 在弹窗容器内查找
                popup = self.page.locator("[class*='popup'], .el-dialog").first
                if popup.is_visible(timeout=5000):
                    locator = popup.locator("button, a, [class*='btn']").filter(has_text="查看详情").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击弹窗内的『查看详情』按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到查看详情按钮时的页面状态")
            raise TimeoutError("在所有位置都未找到『查看详情』按钮")

        # UI 错误巡检
        self.check_ui_errors()

        # 等待详情页加载
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        except Exception:
            pass

    def get_detail_title(self, timeout: int = 10000) -> str:
        """
        获取详情页左上角的『报警详情』文本。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            详情页标题文本
        """
        title_text = ""

        # 策略1: 在主页面查找
        try:
            locator = self.page.locator("text=报警详情").first
            expect(locator).to_be_visible(timeout=timeout)
            title_text = locator.text_content() or ""
        except Exception:
            pass

        # 策略2: 使用 frame_locator 穿透 iframe
        if not title_text:
            try:
                locator = self.page.frame_locator("iframe").locator("text=报警详情").first
                expect(locator).to_be_visible(timeout=timeout)
                title_text = locator.text_content() or ""
            except Exception:
                pass

        # 策略3: 遍历所有 frame 查找
        if not title_text:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=报警详情").first
                    if locator.is_visible(timeout=5000):
                        title_text = locator.text_content() or ""
                        break
                except Exception:
                    continue

        # 策略4: 查找详情弹窗标题
        if not title_text:
            try:
                # 查找 el-dialog 标题
                locator = self.page.locator(".el-dialog .el-dialog__title, .el-dialog .el-dialog__header").first
                if locator.is_visible(timeout=5000):
                    title_text = locator.text_content() or ""
            except Exception:
                pass

        # 截图记录详情页状态
        self.take_allure_screenshot("报警详情页截图")

        return title_text.strip()

    def is_on_monitor_dashboard(self, timeout: int = 10000) -> bool:
        """
        判断是否已在运行监测大屏页面。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            是否在运行监测大屏页面
        """
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
            return self._page_title.is_visible(timeout=timeout)
        except Exception:
            return False

    def is_alarm_list_visible(self, timeout: int = 10000) -> bool:
        """
        验证报警列表弹窗可见。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            报警列表弹窗是否可见
        """
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='dialog'], [class*='panel']").first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            return False

    def is_popup_hidden(self, timeout: int = 10000) -> bool:
        """
        验证弹窗已被隐藏。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗是否已隐藏
        """
        popup_selectors = [
            "[class*='popup']",
            "[class*='modal']",
            "[class*='dialog']",
            "[class*='layer']",
        ]

        for selector in popup_selectors:
            try:
                locator = self.page.locator(selector).first
                expect(locator).to_be_hidden(timeout=timeout)
                return True
            except AssertionError:
                continue

        # 在 frame 中查找弹窗
        for frame in self.page.frames:
            for selector in popup_selectors:
                try:
                    locator = frame.locator(selector).first
                    expect(locator).to_be_hidden(timeout=timeout)
                    return True
                except AssertionError:
                    continue

        return False

    # ============ 未处置预警相关方法 ============

    def click_back_button(self, timeout: int = 15000) -> None:
        """
        点击返回按钮，从详情页返回上一级页面。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到返回按钮
        """
        found_and_clicked = False

        # 截图记录当前状态
        self.take_allure_screenshot("详情页-准备点击返回按钮")

        # 返回按钮选择器列表
        back_selectors = [
            "img.icon-back.cursor-pointer",
            "img[src*='btn-header-back']",
            "img[src*='back']",
            ".back-btn",
            "[class*='back']",
        ]

        # 策略1: 使用 CSS 选择器定位返回按钮
        for selector in back_selectors:
            try:
                locator = self.page.locator(selector).first
                if locator.is_visible(timeout=3000):
                    with allure.step("点击返回按钮"):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
            except Exception:
                continue

        # 策略2: 在 iframe 中查找返回按钮
        if not found_and_clicked:
            for selector in back_selectors:
                try:
                    locator = self.page.frame_locator("iframe").locator(selector).first
                    if locator.is_visible(timeout=3000):
                        with allure.step("点击 iframe 中的返回按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略3: 遍历所有 frame 查找返回按钮
        if not found_and_clicked:
            for frame in self.page.frames:
                for selector in back_selectors:
                    try:
                        locator = frame.locator(selector).first
                        if locator.is_visible(timeout=2000):
                            with allure.step("点击 frame 中的返回按钮"):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                    except Exception:
                        continue
                if found_and_clicked:
                    break

        # 策略4: 查找包含"返回"文本的元素
        if not found_and_clicked:
            try:
                locator = self.page.get_by_text("返回", exact=True).first
                if locator.is_visible(timeout=3000):
                    with allure.step("点击返回文本按钮"):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到返回按钮时的页面状态")
            raise TimeoutError("在所有位置都未找到返回按钮")

        # UI 错误巡检
        self.check_ui_errors()

        # 等待页面切换
        self.page.wait_for_timeout(1000)

    def click_unhandled_early_warning(self, timeout: int = 15000) -> None:
        """
        点击『未处置预警』按钮，打开预警列表弹窗。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击未处置预警按钮
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 截图记录当前状态
        self.take_allure_screenshot("运行监测大屏-准备点击未处置预警")

        # 策略1: 在主页面查找未处置预警按钮
        try:
            locator = self.page.locator("text=未处置预警").first
            if locator.is_visible(timeout=timeout):
                with allure.step("点击『未处置预警』按钮"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
        except Exception:
            pass

        # 策略2: 在 iframe 中查找
        if not found_and_clicked:
            try:
                locator = self.page.frame_locator("iframe").locator("text=未处置预警").first
                if locator.is_visible(timeout=timeout):
                    with allure.step("点击 iframe 中的『未处置预警』按钮"):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
            except Exception:
                pass

        # 策略3: 遍历所有 frame 查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=未处置预警").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击 frame 中的『未处置预警』按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略4: 查找包含"预警"文本的统计项
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("[class*='item'], [class*='stat'], [class*='count']").first
                    if locator.is_visible(timeout=3000):
                        text = locator.text_content() or ""
                        if "未处置" in text and "预警" in text:
                            with allure.step("点击未处置预警统计项"):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到未处置预警按钮时的页面状态")
            raise TimeoutError("在所有位置都未找到『未处置预警』按钮")

        # UI 错误巡检
        self.check_ui_errors()

        # 动态等待弹窗出现
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='dialog'], [class*='panel']").first
            expect(popup_locator).to_be_visible(timeout=5000)
        except Exception:
            pass

    def click_early_warning_locate(self, timeout: int = 15000, no_wait_after: bool = True) -> None:
        """
        在预警列表中点击『定位』按钮。

        Args:
            timeout: 等待超时时间（毫秒）
            no_wait_after: 点击后是否跳过等待（防止 3D 视角移动导致的 TimeoutError）

        Raises:
            TimeoutError: 无法找到定位按钮
        """
        found_and_clicked = False

        # 截图记录当前状态
        self.take_allure_screenshot("预警列表弹窗-准备点击定位")

        # 策略1: 在主页面查找定位按钮
        try:
            locator = self.page.locator("text=定位").first
            if locator.is_visible(timeout=timeout):
                with allure.step("点击预警列表中的『定位』按钮"):
                    if no_wait_after:
                        # 使用 no_wait_after 跳过点击后的等待，避免 3D 视角移动导致的 TimeoutError
                        locator.click(force=True, timeout=timeout, no_wait_after=True)
                    else:
                        locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
        except Exception:
            pass

        # 策略2: 在 iframe 中查找
        if not found_and_clicked:
            try:
                locator = self.page.frame_locator("iframe").locator("text=定位").first
                if locator.is_visible(timeout=timeout):
                    with allure.step("点击 iframe 中的预警定位按钮"):
                        if no_wait_after:
                            locator.click(force=True, timeout=timeout, no_wait_after=True)
                        else:
                            locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
            except Exception:
                pass

        # 策略3: 遍历所有 frame 查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=定位").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击 frame 中的预警定位按钮"):
                            if no_wait_after:
                                locator.click(force=True, timeout=timeout, no_wait_after=True)
                            else:
                                locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略4: 查找表格行中的定位按钮
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    rows = frame.locator("tr, [class*='row'], [class*='item']").all()
                    for row in rows[:5]:
                        try:
                            if row.is_visible(timeout=1000):
                                buttons = row.locator("button, a, span, [class*='btn']").all()
                                for btn in buttons:
                                    try:
                                        text = btn.text_content() or ""
                                        if "定位" in text and btn.is_visible(timeout=500):
                                            with allure.step("点击预警列表行中的定位按钮"):
                                                if no_wait_after:
                                                    btn.click(force=True, timeout=timeout, no_wait_after=True)
                                                else:
                                                    btn.click(force=True, timeout=timeout)
                                                found_and_clicked = True
                                                break
                                    except Exception:
                                        continue
                                if found_and_clicked:
                                    break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到预警定位按钮时的页面状态")
            raise TimeoutError("在预警列表中未找到『定位』按钮")

        # UI 错误巡检
        self.check_ui_errors()

    def click_early_warning_map_marker(self, timeout: int = 15000) -> None:
        """
        点击预警触发的地图打点，触发预警信息弹窗。

        使用矩阵式扫射点击（Grid Click）绕过 3D 坐标偏移问题。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法点击地图打点或弹窗未出现
        """
        found_and_clicked = False

        # 等待地图 FlyTo 动画完成
        self.page.wait_for_timeout(1500)

        # 定义偏移矩阵：中心点及周围多个位置（用于 3D 地图打点检测）
        GRID_CLICK_OFFSETS = [
            (0, 0),       # 中心点
            (0, -20),     # 北
            (0, -40),     # 远北
            (0, 20),      # 南
            (-20, -20),   # 西北
            (20, -20),    # 东北
        ]

        # 预警信息弹窗定位器
        popup_locator = self.page.locator("[class*='popup'], .el-dialog, [class*='infoWindow']").first

        # 策略1: 对 iframe 内的 canvas 元素使用矩阵扫射点击
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=timeout)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

                with allure.step("矩阵式扫射点击预警地图 canvas"):
                    for dx, dy in GRID_CLICK_OFFSETS:
                        x = center_x + dx
                        y = center_y + dy
                        self.page.mouse.click(x, y, delay=200)
                        self.page.wait_for_timeout(500)
                        if popup_locator.is_visible():
                            found_and_clicked = True
                            break
        except Exception:
            pass

        # 策略2: 在主页面查找 canvas 并使用矩阵扫射点击
        if not found_and_clicked:
            try:
                canvas = self.page.locator("canvas").first
                expect(canvas).to_be_visible(timeout=timeout)
                box = canvas.bounding_box()
                if box:
                    center_x = box['x'] + box['width'] / 2
                    center_y = box['y'] + box['height'] / 2

                    with allure.step("矩阵式扫射点击主页预警 canvas"):
                        for dx, dy in GRID_CLICK_OFFSETS:
                            x = center_x + dx
                            y = center_y + dy
                            self.page.mouse.click(x, y, delay=200)
                            self.page.wait_for_timeout(500)
                            if popup_locator.is_visible():
                                found_and_clicked = True
                                break
            except Exception:
                pass

        # 策略3: 遍历所有 iframe 中的 canvas
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    canvas = frame.locator("canvas").first
                    if canvas.is_visible(timeout=3000):
                        box = canvas.bounding_box()
                        if box:
                            center_x = box['x'] + box['width'] / 2
                            center_y = box['y'] + box['height'] / 2

                            with allure.step("矩阵式扫射点击 frame 预警 canvas"):
                                for dx, dy in GRID_CLICK_OFFSETS:
                                    x = center_x + dx
                                    y = center_y + dy
                                    self.page.mouse.click(x, y, delay=200)
                                    self.page.wait_for_timeout(500)
                                    if popup_locator.is_visible():
                                        found_and_clicked = True
                                        break
                            if found_and_clicked:
                                break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("矩阵扫射点击后预警信息弹窗仍未出现")
            raise TimeoutError("矩阵扫射点击后预警信息弹窗仍未出现")

        # UI 错误巡检
        self.check_ui_errors()

    def get_early_warning_popup_title(self, timeout: int = 10000) -> str:
        """
        获取预警信息弹窗的标题文本（期望值为『预警信息』）。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗标题文本
        """
        title_text = ""

        # 截图记录当前状态
        self.take_allure_screenshot("预警信息弹窗截图")

        # 策略1: 在主页面查找"预警信息"文本
        try:
            locator = self.page.locator("text=预警信息").first
            if locator.is_visible(timeout=timeout):
                title_text = locator.text_content() or ""
        except Exception:
            pass

        # 策略2: 在 iframe 中查找
        if not title_text:
            try:
                locator = self.page.frame_locator("iframe").locator("text=预警信息").first
                if locator.is_visible(timeout=timeout):
                    title_text = locator.text_content() or ""
            except Exception:
                pass

        # 策略3: 遍历所有 frame 查找
        if not title_text:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=预警信息").first
                    if locator.is_visible(timeout=5000):
                        title_text = locator.text_content() or ""
                        break
                except Exception:
                    continue

        # 策略4: 查找弹窗标题元素
        if not title_text:
            try:
                locator = self.page.locator(".el-dialog .el-dialog__title, .el-dialog .el-dialog__header, [class*='popup'] [class*='title']").first
                if locator.is_visible(timeout=5000):
                    title_text = locator.text_content() or ""
            except Exception:
                pass

        return title_text.strip()

    def click_early_warning_view_details(self, timeout: int = 15000) -> None:
        """
        在预警信息弹窗中点击『查看详情』按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到查看详情按钮
        """
        found_and_clicked = False

        # 截图记录当前状态
        self.take_allure_screenshot("预警信息弹窗-准备点击查看详情")

        # 策略1: 在主页面查找查看详情按钮
        try:
            locator = self.page.locator("text=查看详情").first
            if locator.is_visible(timeout=timeout):
                with allure.step("点击预警弹窗中的『查看详情』按钮"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
        except Exception:
            pass

        # 策略2: 在 iframe 中查找
        if not found_and_clicked:
            try:
                locator = self.page.frame_locator("iframe").locator("text=查看详情").first
                if locator.is_visible(timeout=timeout):
                    with allure.step("点击 iframe 中的预警查看详情按钮"):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
            except Exception:
                pass

        # 策略3: 遍历所有 frame 查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=查看详情").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击 frame 中的预警查看详情按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略4: 查找弹窗内的按钮
        if not found_and_clicked:
            try:
                popup = self.page.locator("[class*='popup'], .el-dialog").first
                if popup.is_visible(timeout=5000):
                    locator = popup.locator("button, a, [class*='btn']").filter(has_text="查看详情").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击预警弹窗内的『查看详情』按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到预警查看详情按钮时的页面状态")
            raise TimeoutError("在预警信息弹窗中未找到『查看详情』按钮")

        # UI 错误巡检
        self.check_ui_errors()

        # 等待详情页加载
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        except Exception:
            pass
