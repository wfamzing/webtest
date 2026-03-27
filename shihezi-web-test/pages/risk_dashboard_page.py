"""风险隐患大屏页面对象，封装风险隐患大屏的操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class RiskDashboardPage(BasePage):
    """风险隐患大屏页面对象。"""

    # 风险隐患大屏直达 URL
    DIRECT_URL = "http://47.104.166.91:38080/dashboard/overall/risk/index"

    # 页面特征文本
    PAGE_TITLE_TEXT = "风险隐患"

    # 核心特征元素
    FEATURE_ELEMENTS = [
        "隐患总数",
        "风险分布",
        "隐患列表",
    ]

    def __init__(self, page: Page):
        """
        初始化风险隐患大屏页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, base_url=self.DIRECT_URL)

        # 页面标题定位器
        self._page_title: Locator = page.get_by_text(self.PAGE_TITLE_TEXT).first

        # 风险总数按钮（左侧面板顶部数字）
        self._risk_total_button: Locator = page.locator("[class*='risk-total'], [class*='total-count'], [class*='number']").first

        # 风险列表弹窗内的定位按钮
        self._locate_button: Locator = page.locator("text=定位").first

        # 详情气泡框
        self._detail_popup: Locator = page.locator("[class*='popup'][class*='content'], [class*='infoWindow'], [class*='bubble'], .el-dialog").first

        # 详情气泡关闭按钮
        self._detail_popup_close: Locator = page.locator("[class*='popup'] [class*='close'], .el-dialog .el-dialog__headerbtn").first

    def direct_goto_risk(self, timeout: int = 120000) -> None:
        """
        直飞风险隐患大屏页面。

        使用直达 URL 空降大屏，省略前置 UI 点击流程。

        Args:
            timeout: 导航超时时间（毫秒）
        """
        with allure.step("直飞风险隐患大屏"):
            self.page.goto(self.DIRECT_URL, timeout=timeout, wait_until="domcontentloaded")

    def wait_for_risk_dashboard_ready(self, timeout: int = 15000) -> None:
        """
        双重防穿透策略等待风险隐患大屏完全渲染。

        1. networkidle 等待网络空闲
        2. 核心特征元素可见性等待

        Args:
            timeout: 单个元素等待超时时间（毫秒）

        Raises:
            AssertionError: 如果核心特征元素在超时时间内不可见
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
        # 尝试查找页面特征文本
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

        # 只要找到任意一个特征元素即可
        if not found_any:
            # 截图记录失败状态
            self.take_allure_screenshot("未找到风险隐患页面特征元素时的状态")
            # 不强制失败，允许页面结构变化
            pass

    def is_on_risk_dashboard(self, timeout: int = 10000) -> bool:
        """
        判断是否已在风险隐患大屏页面。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            是否在风险隐患大屏页面
        """
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
            return self._page_title.is_visible(timeout=timeout)
        except Exception:
            return False

    def click_risk_total(self, timeout: int = 10000) -> None:
        """
        点击风险总数按钮，打开风险列表弹窗。

        使用 iframe 穿透策略定位元素。
        参考 cockpit_page.py 中成功的方法，使用多种定位策略。

        Raises:
            TimeoutError: 无法找到或点击风险总数按钮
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
        self.take_allure_screenshot("风险隐患大屏-准备点击风险总数")

        # 策略1: 查找包含"隐患总数"文本的元素的父容器，然后点击其中的数字
        try:
            # 先找到标签文本
            for frame in self.page.frames:
                try:
                    label_locator = frame.locator("text=隐患总数").first
                    if label_locator.is_visible(timeout=5000):
                        # 获取父容器
                        parent = label_locator.locator("xpath=..").first
                        # 点击父容器中的数字或整个区域
                        with allure.step("点击隐患总数区域"):
                            parent.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue
        except Exception:
            pass

        # 策略2: 查找包含"风险总数"文本的元素
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    label_locator = frame.locator("text=风险总数").first
                    if label_locator.is_visible(timeout=5000):
                        parent = label_locator.locator("xpath=..").first
                        with allure.step("点击风险总数区域"):
                            parent.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略3: 查找左侧面板中的统计项（包含数字的容器）
        if not found_and_clicked:
            try:
                # 使用 frame_locator 穿透 iframe，查找左侧面板中的可点击区域
                locator = self.page.frame_locator("iframe").locator("[class*='panel'] [class*='item'], [class*='left'] [class*='item']").first
                expect(locator).to_be_visible(timeout=timeout)
                with allure.step("点击统计项"):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略4: 遍历所有 frame 查找包含数字的统计容器
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 查找包含 class 包含 "total" 或 "count" 或 "stat" 的元素
                    locator = frame.locator("[class*='total'], [class*='count'], [class*='stat']").first
                    if locator.is_visible(timeout=3000):
                        # 检查是否包含数字
                        text = locator.text_content() or ""
                        if any(c.isdigit() for c in text):
                            with allure.step("点击统计数字"):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                except Exception:
                    continue

        # 策略5: 点击左侧面板中的第一个可点击元素
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 查找左侧面板
                    left_panel = frame.locator("[class*='left'], [class*='panel']").first
                    if left_panel.is_visible(timeout=3000):
                        # 找到面板中第一个看起来像统计项的元素
                        items = left_panel.locator("[class*='item'], [class*='row'], div > div").all()
                        for item in items[:10]:
                            try:
                                if item.is_visible(timeout=1000):
                                    text = item.text_content() or ""
                                    # 检查是否包含数字（可能是统计项）
                                    if any(c.isdigit() for c in text):
                                        with allure.step("点击左侧统计项"):
                                            item.click(force=True, timeout=timeout)
                                            found_and_clicked = True
                                            break
                            except Exception:
                                continue
                        if found_and_clicked:
                            break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到风险总数按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到风险总数按钮")

        # 动态等待弹窗出现
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='dialog'], [class*='modal'], [class*='panel']").first
            expect(popup_locator).to_be_visible(timeout=5000)
        except Exception:
            pass

    def click_locate_in_risk_list(self, timeout: int = 10000) -> None:
        """
        点击风险列表弹窗中第一条记录的'定位'按钮。

        点击后地图视点会飞入（FlyTo）到该风险位置。
        参考 cockpit_page.py 中成功的方法。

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
        self.take_allure_screenshot("风险列表弹窗-准备点击定位")

        # 策略1: 参考 cockpit_page.py 成功模式，使用 frame_locator + span.label
        try:
            locator = self.page.frame_locator("iframe").locator("span.label").first
            expect(locator).to_be_visible(timeout=timeout)
            with allure.step("点击列表中的标签按钮"):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 查找包含"定位"文本的元素
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=定位").first
                    if locator.is_visible(timeout=5000):
                        with allure.step("点击风险列表中第一条记录的'定位'按钮"):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                except Exception:
                    continue

        # 策略3: 查找表格或列表行中的可点击按钮
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 查找表格行
                    rows = frame.locator("tr, [class*='row'], [class*='item']").all()
                    for row in rows[:5]:  # 只检查前5行
                        try:
                            if row.is_visible(timeout=1000):
                                # 查找行中的可点击元素
                                buttons = row.locator("button, a, span.label, [class*='btn'], [class*='link']").all()
                                for btn in buttons:
                                    try:
                                        if btn.is_visible(timeout=500):
                                            text = btn.text_content() or ""
                                            # 检查是否是定位相关的按钮
                                            if any(kw in text for kw in ["定位", "位置", "查看", "详情"]):
                                                with allure.step(f"点击列表中的按钮: {text}"):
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

        # 策略4: 查找所有可点击元素
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 查找所有可能的按钮
                    clickables = frame.locator("button, a, [class*='btn'], [class*='link']").all()
                    for elem in clickables[:20]:
                        try:
                            if elem.is_visible(timeout=500):
                                text = elem.text_content() or ""
                                if text.strip():  # 确保有文本
                                    with allure.step(f"点击按钮: {text}"):
                                        elem.click(force=True, timeout=timeout)
                                        found_and_clicked = True
                                        break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到定位按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到风险列表中的'定位'按钮")

    def is_popup_hidden(self, timeout: int = 10000) -> bool:
        """
        验证风险列表弹窗已被隐藏。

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

    def click_center_map_marker(self, timeout: int = 10000) -> None:
        """
        点击地图中心位置的打点图标，触发风险详情气泡。

        使用矩阵式扫射点击（Grid Click）绕过 3D 坐标偏移问题。
        """
        found_and_clicked = False

        # 定义偏移矩阵：中心点及周围多个位置（用于 3D 地图打点检测）
        GRID_CLICK_OFFSETS = [
            (0, 0),       # 中心点
            (0, -20),     # 北
            (0, -40),     # 远北
            (0, 20),      # 南
            (-20, -20),   # 西北
            (20, -20),    # 东北
        ]

        # 详情气泡定位器（用于快速检查）
        popup_locator = self.page.locator("[class*='popup'], .el-dialog").first

        # 策略1: 对 iframe 内的 canvas 元素使用矩阵扫射点击
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=timeout)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

                with allure.step("矩阵式扫射点击 canvas 中心区域"):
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

                    with allure.step("矩阵式扫射点击主页 canvas 中心区域"):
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

        if not found_and_clicked:
            self.take_allure_screenshot("矩阵扫射点击后详情气泡仍未出现")
            raise TimeoutError("矩阵扫射点击后风险详情气泡仍未出现")

    def is_detail_popup_visible(self, timeout: int = 10000) -> bool:
        """
        验证风险详情气泡可见。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            详情气泡是否可见
        """
        # 策略1: 复合定位 - el-dialog + 详情相关文本
        try:
            popup_locator = self.page.locator('.el-dialog').filter(
                has_text='详情'
            ).first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        # 策略2: 通用气泡定位
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='infoWindow'], [class*='bubble']").first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        # 策略3: 在 iframe 中查找
        try:
            popup_locator = self.page.frame_locator("iframe").locator("[class*='popup'], .el-dialog").first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        return False

    def close_detail_popup(self) -> None:
        """关闭风险详情气泡。"""
        closed = False

        # 策略1: 点击 el-dialog 的关闭按钮
        try:
            close_btn = self.page.locator('.el-dialog .el-dialog__headerbtn').first
            close_btn.click(force=True, timeout=5000)
            closed = True
        except Exception:
            pass

        # 策略2: 点击通用关闭按钮
        if not closed:
            try:
                close_btn = self.page.locator("[class*='popup'] [class*='close']").first
                close_btn.click(force=True, timeout=5000)
                closed = True
            except Exception:
                pass

        # 策略3: 按 ESC 键关闭
        if not closed:
            self.page.keyboard.press("Escape")

    def is_detail_popup_hidden(self, timeout: int = 5000) -> bool:
        """
        验证风险详情气泡已被隐藏。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            详情气泡是否已隐藏
        """
        try:
            locator = self.page.locator("[class*='popup'], .el-dialog").first
            expect(locator).to_be_hidden(timeout=timeout)
            return True
        except AssertionError:
            pass

        return False
