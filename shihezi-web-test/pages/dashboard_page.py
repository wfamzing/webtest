"""通用驾驶舱页面对象基类，封装供水/排水/燃气/热力驾驶舱的共用操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class DashboardPage(BasePage):
    """
    通用驾驶舱页面对象基类。

    提供监测设备、未处置报警、未处置预警等模块的通用操作方法。
    子类需定义：
        - DIRECT_URL: 驾驶舱直达 URL
        - PAGE_TITLE_TEXT: 页面主标题文本
        - MONITORING_EQUIPMENT_TABS: 监测设备详情页 Tab 列表
    """

    # 子类必须定义的类常量
    DIRECT_URL: str = ""
    PAGE_TITLE_TEXT: str = ""
    MONITORING_EQUIPMENT_TABS: list[str] = []

    # 矩阵扫射点击偏移量（用于 3D 地图打点）
    GRID_CLICK_OFFSETS = [
        (0, 0),       # 中心点
        (0, -20),     # 北
        (0, -40),     # 远北
        (0, 20),      # 南
        (-20, -20),   # 西北
        (20, -20),    # 东北
    ]

    def __init__(self, page: Page):
        """
        初始化驾驶舱页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, base_url=self.DIRECT_URL)

        # 列表弹窗定位器
        self._list_popup: Locator = page.locator(
            ".el-dialog, [class*='popup'], [class*='modal']"
        ).first

        # 弹窗标题定位器
        self._popup_title: Locator = page.locator(
            ".el-dialog__title, [class*='dialog'] [class*='title']"
        ).first

        # 弹窗关闭按钮
        self._popup_close_btn: Locator = page.locator(
            ".el-dialog__headerbtn, [class*='dialog'] [class*='close']"
        ).first

        # 定位按钮（在列表弹窗中）
        self._locate_button: Locator = page.locator("text=定位").first

    # ==================== 页面导航方法 ====================

    @allure.step("进入驾驶舱")
    def enter_dashboard(self, timeout: int = 120000) -> None:
        """
        直接访问驾驶舱 URL 并验证主标题。

        Args:
            timeout: 导航超时时间（毫秒）
        """
        self.page.goto(self.DIRECT_URL, timeout=timeout, wait_until="domcontentloaded")
        self._wait_for_page_ready(timeout=30000)

        # 验证主标题
        title = self.get_main_dashboard_title()
        keyword = self._get_title_keyword()
        assert self.PAGE_TITLE_TEXT in title or keyword in title, \
            f"主标题验证失败，期望包含'{self.PAGE_TITLE_TEXT}'，实际为'{title}'"
        self.take_allure_screenshot(f"{keyword}驾驶舱-初始状态")

    def _get_title_keyword(self) -> str:
        """
        从 PAGE_TITLE_TEXT 中提取关键词（如"供水"、"排水"）。

        Returns:
            标题关键词
        """
        if "供水" in self.PAGE_TITLE_TEXT:
            return "供水"
        elif "排水" in self.PAGE_TITLE_TEXT:
            return "排水"
        elif "燃气" in self.PAGE_TITLE_TEXT:
            return "燃气"
        elif "供热" in self.PAGE_TITLE_TEXT or "热力" in self.PAGE_TITLE_TEXT:
            return "热力"
        return ""

    def _wait_for_page_ready(self, timeout: int = 30000) -> None:
        """
        等待驾驶舱页面完全渲染。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待驾驶舱页面渲染"):
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

            try:
                self.page.wait_for_load_state("networkidle", timeout=timeout)
            except Exception:
                pass

            for frame in self.page.frames:
                try:
                    frame.wait_for_load_state("domcontentloaded", timeout=15000)
                except Exception:
                    pass

    @allure.step("获取大屏主标题")
    def get_main_dashboard_title(self, timeout: int = 15000) -> str:
        """
        获取大屏顶部标题文本。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            大屏主标题文本
        """
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            pass

        keyword = self._get_title_keyword()

        # 策略1: iframe 内查找关键词相关文本
        if keyword:
            try:
                for frame in self.page.frames:
                    try:
                        locator = frame.locator(f"text={keyword}").first
                        if locator.is_visible(timeout=5000):
                            text = locator.text_content(timeout=5000) or ""
                            if text.strip():
                                return text.strip()
                    except Exception:
                        continue
            except Exception:
                pass

        # 策略2: 主页面 get_by_text
        try:
            locator = self.page.get_by_text(self.PAGE_TITLE_TEXT, exact=False).first
            if locator.is_visible(timeout=timeout):
                text = locator.text_content(timeout=timeout) or ""
                if text.strip():
                    return text.strip()
        except Exception:
            pass

        # 策略3: frame_locator
        try:
            locator = self.page.frame_locator("iframe").get_by_text(keyword, exact=False).first
            if locator.is_visible(timeout=timeout):
                text = locator.text_content(timeout=timeout) or ""
                if text.strip():
                    return text.strip()
        except Exception:
            pass

        # 策略4: 标题元素定位
        try:
            locator = self.page.locator("[class*='title']").first
            if locator.is_visible(timeout=timeout):
                text = locator.text_content(timeout=timeout) or ""
                if text.strip():
                    return text.strip()
        except Exception:
            pass

        self.take_allure_screenshot("获取主标题失败")
        return ""

    def _wait_for_list_popup_visible(self, timeout: int = 10000) -> None:
        """
        等待列表弹窗可见。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待列表弹窗出现"):
            try:
                expect(self._list_popup).to_be_visible(timeout=timeout)
                return
            except AssertionError:
                pass

            for frame in self.page.frames:
                try:
                    dialog = frame.locator(".el-dialog, [class*='popup']").first
                    expect(dialog).to_be_visible(timeout=5000)
                    return
                except AssertionError:
                    continue

    # ==================== 监测设备模块相关方法 ====================

    @allure.step("点击监测设备模块")
    def click_monitoring_equipment(self, timeout: int = 15000) -> None:
        """
        点击大屏上的「监测设备」模块。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击监测设备模块
        """
        found_and_clicked = False

        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 策略1: 主页面查找
        try:
            locators = self.page.get_by_text("监测设备", exact=False).all()
            for locator in locators:
                try:
                    if locator.is_visible(timeout=2000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
                except Exception:
                    continue
        except Exception:
            pass

        # 策略2: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text("监测设备", exact=False).all()
                    for locator in locators:
                        try:
                            if locator.is_visible(timeout=2000):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到监测设备模块")
            raise TimeoutError("未找到监测设备模块")

        self._wait_for_list_popup_visible(timeout=timeout)
        self.check_ui_errors()
        self.take_allure_screenshot("点击监测设备后弹窗状态")

    @allure.step("点击弹窗「更多」按钮")
    def click_popup_more_button(self, timeout: int = 10000) -> None:
        """
        在弹出的列表中点击「更多」按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击更多按钮
        """
        found_and_clicked = False

        # 策略1: 主页面查找「更多」
        try:
            locators = self.page.get_by_text("更多", exact=True).all()
            for locator in locators:
                try:
                    if locator.is_visible(timeout=2000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
                except Exception:
                    continue
        except Exception:
            pass

        # 策略2: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text("更多", exact=True).all()
                    for locator in locators:
                        try:
                            if locator.is_visible(timeout=2000):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到更多按钮")
            raise TimeoutError("未找到「更多」按钮")

        self._wait_for_list_popup_visible(timeout=timeout)
        self.check_ui_errors()
        self.take_allure_screenshot("点击更多后列表弹窗状态")

    @allure.step("点击定位按钮")
    def click_locate_button(self, timeout: int = 10000) -> None:
        """
        点击定位按钮。

        使用 no_wait_after=True 避免等待页面导航。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到定位按钮
        """
        found_and_clicked = False

        # 策略1: 主页面
        try:
            if self._locate_button.is_visible(timeout=3000):
                self._locate_button.click(force=True, timeout=timeout, no_wait_after=True)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: iframe 内
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    btn = frame.locator("text=定位").first
                    if btn.is_visible(timeout=3000):
                        btn.click(force=True, timeout=timeout, no_wait_after=True)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        # 策略3: 表格行中的定位按钮
        if not found_and_clicked:
            try:
                locator = self.page.locator("table tr:has-text('定位')").first.locator("text=定位").first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout, no_wait_after=True)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到定位按钮")
            raise TimeoutError("未找到定位按钮")

        self.page.wait_for_timeout(2000)
        self.take_allure_screenshot("点击定位按钮后状态")

    @allure.step("点击地图打点")
    def click_map_marker(self, timeout: int = 10000) -> None:
        """
        点击地图打点，等待详情弹窗出现。

        使用矩阵扫射策略处理 3D 地图点击。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 点击后详情弹窗未出现
        """
        found_and_clicked = False

        detail_popup = self.page.locator(".el-dialog:visible, [class*='detail']:visible, [class*='popup']:visible").first

        # 策略1: iframe 内 canvas 矩阵扫射
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=timeout)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

                with allure.step("矩阵扫射点击 canvas"):
                    for dx, dy in self.GRID_CLICK_OFFSETS:
                        x = center_x + dx
                        y = center_y + dy
                        self.page.mouse.click(x, y, delay=200)
                        self.page.wait_for_timeout(500)
                        if detail_popup.is_visible():
                            found_and_clicked = True
                            break
        except Exception:
            pass

        # 策略2: 主页面 canvas
        if not found_and_clicked:
            try:
                canvas = self.page.locator("canvas").first
                expect(canvas).to_be_visible(timeout=timeout)
                box = canvas.bounding_box()
                if box:
                    center_x = box['x'] + box['width'] / 2
                    center_y = box['y'] + box['height'] / 2

                    with allure.step("矩阵扫射点击主页 canvas"):
                        for dx, dy in self.GRID_CLICK_OFFSETS:
                            x = center_x + dx
                            y = center_y + dy
                            self.page.mouse.click(x, y, delay=200)
                            self.page.wait_for_timeout(500)
                            if detail_popup.is_visible():
                                found_and_clicked = True
                                break
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("点击打点后详情弹窗未出现")
            raise TimeoutError("点击地图打点后详情弹窗未出现")

        self.page.wait_for_timeout(1000)
        self.check_ui_errors()
        self.take_allure_screenshot("详情弹窗出现")

    @allure.step("切换设备详情页 Tab: {tab_name}")
    def switch_equipment_detail_tab(self, tab_name: str, timeout: int = 10000) -> None:
        """
        切换设备详情页内的 Tab 页签。

        Args:
            tab_name: Tab 名称
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击 Tab
        """
        found_and_clicked = False

        # 策略1: Element Plus Tab 组件
        try:
            locator = self.page.locator(f".el-tabs__item:has-text('{tab_name}')").first
            if locator.is_visible(timeout=3000):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: iframe 内 Tab
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator(f".el-tabs__item:has-text('{tab_name}')").first
                    if locator.is_visible(timeout=3000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        # 策略3: 直接文本匹配
        if not found_and_clicked:
            try:
                locator = self.page.get_by_text(tab_name, exact=True).first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot(f"未找到Tab'{tab_name}'")
            raise TimeoutError(f"未找到 Tab '{tab_name}'")

        self.page.wait_for_timeout(500)
        self.check_ui_errors()
        self.take_allure_screenshot(f"切换到Tab'{tab_name}'后状态")

    # ==================== 未处置报警模块相关方法 ====================

    @allure.step("点击『未处置报警』按钮")
    def click_unhandled_alarm(self, timeout: int = 15000) -> None:
        """
        点击大屏上的『未处置报警』按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击按钮
        """
        self._click_text_button_with_fallback("未处置报警", timeout)

    # ==================== 未处置预警模块相关方法 ====================

    @allure.step("点击『未处置预警』按钮")
    def click_unhandled_early_warning(self, timeout: int = 15000) -> None:
        """
        点击大屏上的『未处置预警』按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击按钮
        """
        self._click_text_button_with_fallback("未处置预警", timeout)

    # ==================== 详情页与路由方法 ====================

    @allure.step("点击查看详情按钮")
    def click_view_details(self, timeout: int = 10000) -> None:
        """
        在弹窗中点击『查看详情』按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击按钮
        """
        found_and_clicked = False

        # 策略1: 主页面查找
        try:
            locators = self.page.get_by_text("查看详情", exact=False).all()
            for locator in locators:
                try:
                    if locator.is_visible(timeout=2000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
                except Exception:
                    continue
        except Exception:
            pass

        # 策略2: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text("查看详情", exact=False).all()
                    for locator in locators:
                        try:
                            if locator.is_visible(timeout=2000):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到『查看详情』按钮")
            raise TimeoutError("未找到『查看详情』按钮")

        self.page.wait_for_timeout(2000)
        self.take_allure_screenshot("点击查看详情后状态")

    @allure.step("验证详情页标题: {expected_title}")
    def verify_detail_page_title(self, expected_title: str, timeout: int = 10000) -> None:
        """
        验证进入详情页后的页面标题。

        Args:
            expected_title: 期望的标题文本
            timeout: 等待超时时间（毫秒）

        Raises:
            AssertionError: 标题验证失败
        """
        title_found = False

        # 策略1: 页面标题元素
        try:
            title_locator = self.page.locator(".el-dialog__title, [class*='title']").first
            if title_locator.is_visible(timeout=timeout):
                title_text = title_locator.text_content() or ""
                if expected_title in title_text:
                    title_found = True
        except Exception:
            pass

        # 策略2: iframe 内标题
        if not title_found:
            for frame in self.page.frames:
                try:
                    title_locator = frame.locator(".el-dialog__title, [class*='title']").first
                    if title_locator.is_visible(timeout=5000):
                        title_text = title_locator.text_content() or ""
                        if expected_title in title_text:
                            title_found = True
                            break
                except Exception:
                    continue

        # 策略3: 页面文本搜索
        if not title_found:
            try:
                locator = self.page.get_by_text(expected_title, exact=False).first
                if locator.is_visible(timeout=timeout):
                    title_found = True
            except Exception:
                pass

        self.take_allure_screenshot(f"详情页标题验证-期望'{expected_title}'")

        if not title_found:
            raise AssertionError(f"未找到包含'{expected_title}'的标题")

    @allure.step("点击返回按钮")
    def click_back_button(self, timeout: int = 15000) -> None:
        """
        使用 CSS 选择器点击返回按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击返回按钮
        """
        found_and_clicked = False

        # 策略1: 指定的 CSS 选择器
        try:
            locator = self.page.locator("img.icon-back.cursor-pointer").first
            if locator.is_visible(timeout=3000):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 通用返回按钮选择器
        if not found_and_clicked:
            try:
                locator = self.page.locator("img[class*='back'], [class*='icon-back']").first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略3: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("img.icon-back.cursor-pointer, img[class*='back']").first
                    if locator.is_visible(timeout=3000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        # 策略4: 包含"返回"文本的元素
        if not found_and_clicked:
            try:
                locators = self.page.get_by_text("返回", exact=False).all()
                for locator in locators:
                    try:
                        if locator.is_visible(timeout=2000):
                            locator.click(force=True, timeout=timeout)
                            found_and_clicked = True
                            break
                    except Exception:
                        continue
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到返回按钮")
            raise TimeoutError("未找到返回按钮")

        self.page.wait_for_timeout(2000)
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
        except Exception:
            pass

        self.take_allure_screenshot("返回驾驶舱后状态")

    # ==================== 弹窗管理方法 ====================

    @allure.step("关闭所有弹窗")
    def close_all_popups(self, timeout: int = 10000) -> None:
        """
        智能关闭多层弹窗。

        关闭顺序：先关详情弹窗，再关列表弹窗。
        """
        # Step 1: 尝试关闭详情弹窗
        try:
            detail_popup = self.page.locator(".el-dialog:visible").first
            if detail_popup.is_visible(timeout=1000):
                close_btn = self.page.locator(".el-dialog__headerbtn:visible").first
                close_btn.click(force=True, timeout=5000)
                expect(detail_popup).to_be_hidden(timeout=timeout)
        except Exception:
            pass

        # Step 2: 尝试关闭列表弹窗
        try:
            list_popup = self.page.locator("[class*='popup']:visible, .el-dialog:visible").first
            if list_popup.is_visible(timeout=1000):
                close_btn = self.page.locator(
                    "[class*='popup'] [class*='close']:visible, .el-dialog__headerbtn:visible"
                ).first
                close_btn.click(force=True, timeout=5000)
                expect(list_popup).to_be_hidden(timeout=timeout)
        except Exception:
            pass

        # Step 3: iframe 内弹窗清理
        try:
            for frame in self.page.frames:
                try:
                    dialog = frame.locator(".el-dialog:visible, [class*='popup']:visible").first
                    if dialog.is_visible(timeout=1000):
                        close_btn = frame.locator(
                            ".el-dialog__headerbtn:visible, [class*='close']:visible"
                        ).first
                        close_btn.click(force=True, timeout=3000)
                except Exception:
                    continue
        except Exception:
            pass

        # Step 4: ESC 键兜底
        try:
            self.page.keyboard.press("Escape")
        except Exception:
            pass

        # Step 5: 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        self.take_allure_screenshot("所有弹窗关闭后状态")

    @allure.step("验证弹窗已关闭")
    def is_all_popups_closed(self, timeout: int = 5000) -> bool:
        """
        验证所有弹窗都已关闭。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            所有弹窗是否都已关闭
        """
        try:
            popup = self.page.locator(".el-dialog:visible, [class*='popup']:visible").first
            expect(popup).to_be_hidden(timeout=timeout)
            return True
        except AssertionError:
            return False

    # ==================== 私有通用方法 ====================

    def _click_text_button_with_fallback(
        self,
        button_text: str,
        timeout: int = 15000,
        wait_for_popup: bool = True
    ) -> None:
        """
        通用的文本按钮点击方法。

        Args:
            button_text: 按钮文本
            timeout: 超时时间（毫秒）
            wait_for_popup: 是否等待弹窗出现

        Raises:
            TimeoutError: 无法找到或点击按钮
        """
        found_and_clicked = False

        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 策略1: 主页面查找
        try:
            locators = self.page.get_by_text(button_text, exact=False).all()
            for locator in locators:
                try:
                    if locator.is_visible(timeout=2000):
                        locator.click(force=True, timeout=timeout)
                        found_and_clicked = True
                        break
                except Exception:
                    continue
        except Exception:
            pass

        # 策略2: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text(button_text, exact=False).all()
                    for locator in locators:
                        try:
                            if locator.is_visible(timeout=2000):
                                locator.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                        except Exception:
                            continue
                    if found_and_clicked:
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot(f"未找到『{button_text}』按钮")
            raise TimeoutError(f"未找到『{button_text}』按钮")

        if wait_for_popup:
            self._wait_for_list_popup_visible(timeout=timeout)

        self.take_allure_screenshot(f"点击『{button_text}』后状态")
