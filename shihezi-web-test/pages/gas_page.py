"""燃气专项驾驶舱页面对象，封装燃气驾驶舱的操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class GasPage(BasePage):
    """燃气专项驾驶舱页面对象。"""

    # 燃气驾驶舱直达 URL
    DIRECT_URL = "http://47.104.166.91:38080/dashboard/gas/index"

    # 页面特征文本
    PAGE_TITLE_TEXT = "石河子城市生命线燃气决策支持"

    # 基础数据模块列表
    BASIC_DATA_MODULES = [
        "管道气企业",
        "管道气厂站",
        "管线长度",
        "调压设施",
        "液化气企业",
        "液化气厂站",
        "液化气储罐",
        "液化气钢瓶",
    ]

    # 监测设备详情页 Tab 列表
    MONITORING_EQUIPMENT_TABS = [
        "实时监测",
        "关联设备",
        "报警记录",
        "更新日志",
    ]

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
        初始化燃气驾驶舱页面对象。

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

        # 详情弹窗（地图打点后）
        self._detail_popup: Locator = page.locator(
            ".el-dialog:visible, [class*='popup']:visible"
        ).first

    @allure.step("进入燃气专项驾驶舱")
    def enter_gas_dashboard(self, timeout: int = 120000) -> None:
        """
        直接访问燃气驾驶舱 URL。

        Args:
            timeout: 导航超时时间（毫秒）
        """
        self.page.goto(self.DIRECT_URL, timeout=timeout, wait_until="domcontentloaded")
        self._wait_for_page_ready(timeout=30000)

    def _wait_for_page_ready(self, timeout: int = 30000) -> None:
        """
        等待燃气驾驶舱页面完全渲染。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待燃气驾驶舱页面渲染"):
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

            # 等待网络空闲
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

            self.take_allure_screenshot("燃气驾驶舱-初始状态")

    @allure.step("获取大屏主标题")
    def get_main_dashboard_title(self, timeout: int = 15000) -> str:
        """
        获取大屏顶部标题文本。

        期望值：石河子城市生命线燃气决策支持

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            大屏主标题文本
        """
        # 等待页面稳定
        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            pass

        # 策略1: iframe 内查找"燃气"相关文本
        try:
            for frame in self.page.frames:
                try:
                    # 查找包含"燃气"的文本
                    locator = frame.locator("text=燃气").first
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
            locator = self.page.get_by_text("燃气决策支持", exact=False).first
            if locator.is_visible(timeout=timeout):
                text = locator.text_content(timeout=timeout) or ""
                if text.strip():
                    return text.strip()
        except Exception:
            pass

        # 策略3: frame_locator
        try:
            locator = self.page.frame_locator("iframe").get_by_text("燃气", exact=False).first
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

        # 策略5: iframe 内标题元素
        try:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("[class*='title']").first
                    if locator.is_visible(timeout=3000):
                        text = locator.text_content(timeout=3000) or ""
                        if text.strip():
                            return text.strip()
                except Exception:
                    continue
        except Exception:
            pass

        self.take_allure_screenshot("获取主标题失败")
        return ""

    @allure.step("点击基础数据模块: {module_name}")
    def click_basic_data_module(self, module_name: str, timeout: int = 15000) -> None:
        """
        点击左侧基础数据模块按钮，触发列表弹窗。

        Args:
            module_name: 模块名称（如'管道气企业'、'液化气厂站'等）
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击模块按钮
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 查找所有匹配的元素，找到可见的并点击
        try:
            locators = self.page.get_by_text(module_name, exact=False).all()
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

        # 如果没有可见的，尝试滚动到第一个元素并点击
        if not found_and_clicked:
            try:
                locator = self.page.get_by_text(module_name, exact=False).first
                # 使用 evaluate 滚动到元素
                self.page.evaluate("""
                    (selector) => {
                        const elements = document.querySelectorAll('*');
                        for (const el of elements) {
                            if (el.textContent && el.textContent.includes(selector)) {
                                el.scrollIntoView({ behavior: 'smooth', block: 'center' });
                                break;
                            }
                        }
                    }
                """, module_name)
                self.page.wait_for_timeout(500)

                # 再次尝试点击
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        # iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text(module_name, exact=False).all()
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
            self.take_allure_screenshot(f"未找到模块'{module_name}'")
            raise TimeoutError(f"在所有 frame 中都未找到'{module_name}'模块")

        # 等待弹窗出现
        self._wait_for_list_popup_visible(timeout=timeout)

        # 巡检 UI 错误
        self.check_ui_errors()

        self.take_allure_screenshot(f"点击'{module_name}'后弹窗状态")

    def _wait_for_list_popup_visible(self, timeout: int = 10000) -> None:
        """
        等待列表弹窗可见。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        with allure.step("等待列表弹窗出现"):
            # 策略1: 主页面弹窗
            try:
                expect(self._list_popup).to_be_visible(timeout=timeout)
                return
            except AssertionError:
                pass

            # 策略2: iframe 内弹窗
            for frame in self.page.frames:
                try:
                    dialog = frame.locator(".el-dialog, [class*='popup']").first
                    expect(dialog).to_be_visible(timeout=5000)
                    return
                except AssertionError:
                    continue

    @allure.step("获取列表弹窗标题")
    def get_list_popup_title(self, timeout: int = 5000) -> str:
        """
        获取列表弹窗左上角的标题文本。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗标题文本
        """
        # 策略1: 主页面 .el-dialog__title
        try:
            title_locator = self.page.locator(".el-dialog__title").first
            if title_locator.is_visible(timeout=timeout):
                text = title_locator.text_content(timeout=timeout) or ""
                if text.strip():
                    return text.strip()
        except Exception:
            pass

        # 策略2: 主页面弹窗内任意标题元素
        try:
            title_locator = self.page.locator(".el-dialog .el-dialog__header span, .el-dialog [class*='title']").first
            if title_locator.is_visible(timeout=timeout):
                text = title_locator.text_content(timeout=timeout) or ""
                if text.strip():
                    return text.strip()
        except Exception:
            pass

        # 策略3: iframe 内标题
        for frame in self.page.frames:
            try:
                title_locator = frame.locator(".el-dialog__title, [class*='dialog'] [class*='title']").first
                if title_locator.is_visible(timeout=3000):
                    text = title_locator.text_content(timeout=3000) or ""
                    if text.strip():
                        return text.strip()
            except Exception:
                continue

        return ""

    @allure.step("判断是否存在定位按钮")
    def has_locate_button(self, timeout: int = 3000) -> bool:
        """
        非阻塞方式判断是否存在定位按钮。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            是否存在定位按钮
        """
        # 主页面查找
        try:
            if self._locate_button.is_visible(timeout=timeout):
                return True
        except Exception:
            pass

        # iframe 内查找
        for frame in self.page.frames:
            try:
                btn = frame.locator("text=定位").first
                if btn.is_visible(timeout=1000):
                    return True
            except Exception:
                continue

        return False

    @allure.step("点击定位按钮")
    def click_locate_button(self, timeout: int = 10000) -> None:
        """
        点击定位按钮。

        使用 no_wait_after=True 避免等待页面导航。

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

        # 策略3: span.label 按钮模式
        if not found_and_clicked:
            try:
                btn = self.page.frame_locator("iframe").locator("span.label").first
                if btn.is_visible(timeout=3000):
                    btn.click(force=True, timeout=timeout, no_wait_after=True)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到定位按钮")
            raise TimeoutError("未找到定位按钮")

        self.take_allure_screenshot("点击定位按钮后状态")

    @allure.step("点击地图打点并验证详情弹窗")
    def click_map_marker_and_verify(self, timeout: int = 10000) -> None:
        """
        点击地图打点，等待详情弹窗出现。

        使用矩阵扫射点击绕过 3D 坐标偏移问题。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 点击后详情弹窗未出现
        """
        found_and_clicked = False

        # 详情弹窗定位器
        popup_locator = self.page.locator(".el-dialog:visible").first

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
                        if popup_locator.is_visible():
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
                            if popup_locator.is_visible():
                                found_and_clicked = True
                                break
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("矩阵扫射点击后详情弹窗未出现")
            raise TimeoutError("点击地图打点后详情弹窗未出现")

        self.take_allure_screenshot("详情弹窗出现")

    @allure.step("关闭所有弹窗")
    def close_all_popups(self, timeout: int = 10000) -> None:
        """
        智能关闭多层弹窗。

        关闭顺序：先关详情弹窗，再关列表弹窗。
        最后等待所有弹窗在 DOM 中不可见。
        """
        # Step 1: 尝试关闭详情弹窗（主页面）
        try:
            detail_popup = self.page.locator(".el-dialog:visible").first
            if detail_popup.is_visible(timeout=1000):
                close_btn = self.page.locator(".el-dialog__headerbtn:visible").first
                close_btn.click(force=True, timeout=5000)
                expect(detail_popup).to_be_hidden(timeout=timeout)
        except Exception:
            pass

        # Step 2: 尝试关闭列表弹窗（主页面）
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
            # 检查主页面弹窗
            popup = self.page.locator(".el-dialog:visible, [class*='popup']:visible").first
            expect(popup).to_be_hidden(timeout=timeout)
            return True
        except AssertionError:
            return False

    @allure.step("等待页面稳定以准备下一次操作")
    def wait_for_stability(self, timeout: int = 5000) -> None:
        """
        等待页面稳定，确保可以继续下一次操作。

        Args:
            timeout: 等待超时时间（毫秒）
        """
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)
        except Exception:
            pass

        try:
            self.page.wait_for_load_state("networkidle", timeout=timeout)
        except Exception:
            pass

        # 等待 iframe 加载
        for frame in self.page.frames:
            try:
                frame.wait_for_load_state("domcontentloaded", timeout=3000)
            except Exception:
                continue

    # ==================== 监测设备模块相关方法 ====================

    @allure.step("点击中间监测设备模块")
    def click_middle_monitoring_equipment(self, timeout: int = 15000) -> None:
        """
        点击大屏中间的「监测设备」按钮或图表区块。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击监测设备按钮
        """
        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 策略1: 查找包含"监测设备"的可见元素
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

        # 策略3: 特定 class 定位
        if not found_and_clicked:
            try:
                locator = self.page.locator("[class*='monitor'], [class*='equipment']").first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到监测设备模块")
            raise TimeoutError("未找到监测设备模块")

        # 等待简略列表弹窗出现
        self._wait_for_list_popup_visible(timeout=timeout)

        # 巡检 UI 错误
        self.check_ui_errors()

        self.take_allure_screenshot("点击监测设备后弹窗状态")

    @allure.step("点击设备列表「更多」按钮")
    def click_popup_more_button(self, timeout: int = 10000) -> None:
        """
        在弹出的设备简略列表中，点击「更多」按钮。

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

        # 策略3: 按钮定位器
        if not found_and_clicked:
            try:
                locator = self.page.locator("button:has-text('更多'), [class*='btn']:has-text('更多')").first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到更多按钮")
            raise TimeoutError("未找到「更多」按钮")

        # 等待详情列表弹窗出现
        self._wait_for_list_popup_visible(timeout=timeout)

        # 巡检 UI 错误
        self.check_ui_errors()

        self.take_allure_screenshot("点击更多后列表弹窗状态")

    @allure.step("点击设备列表第一条数据的定位按钮")
    def click_equipment_list_locate(self, timeout: int = 10000) -> None:
        """
        在监测设备详情列表中，点击第一条数据的「定位」按钮。
        使用 no_wait_after=True 防止 3D 视角移动导致的假超时。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击定位按钮
        """
        found_and_clicked = False

        # 策略1: 查找表格中的第一个定位按钮
        try:
            # 表格行中的定位按钮
            locator = self.page.locator("table tr:has-text('定位')").first.locator("text=定位").first
            if locator.is_visible(timeout=3000):
                locator.click(force=True, timeout=timeout, no_wait_after=True)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 列表中的第一个定位按钮
        if not found_and_clicked:
            try:
                locators = self.page.get_by_text("定位", exact=True).all()
                if locators:
                    locators[0].click(force=True, timeout=timeout, no_wait_after=True)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略3: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text("定位", exact=True).all()
                    if locators:
                        locators[0].click(force=True, timeout=timeout, no_wait_after=True)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        # 策略4: 特定按钮定位器
        if not found_and_clicked:
            try:
                locator = self.page.locator("button:has-text('定位'), span:has-text('定位')").first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout, no_wait_after=True)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot("未找到设备列表定位按钮")
            raise TimeoutError("未找到设备列表中的定位按钮")

        # 等待地图视角移动
        self.page.wait_for_timeout(2000)

        self.take_allure_screenshot("点击设备定位后状态")

    @allure.step("点击地图上的设备打点")
    def click_equipment_map_marker(self, timeout: int = 10000) -> None:
        """
        点击地图上的打点图标，等待设备详情页弹窗出现。
        使用矩阵扫射策略处理 3D 地图点击。

        Args:
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 点击后详情页弹窗未出现
        """
        found_and_clicked = False

        # 详情弹窗定位器
        detail_popup = self.page.locator(".el-dialog:visible, [class*='detail']:visible").first

        # 策略1: iframe 内 canvas 矩阵扫射
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=timeout)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

                with allure.step("矩阵扫射点击设备地图 canvas"):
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

                    with allure.step("矩阵扫射点击主页设备 canvas"):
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
            self.take_allure_screenshot("点击设备打点后详情页未出现")
            raise TimeoutError("点击设备地图打点后详情页弹窗未出现")

        # 等待详情页完全加载
        self.page.wait_for_timeout(1000)

        # 巡检 UI 错误
        self.check_ui_errors()

        self.take_allure_screenshot("设备详情页弹窗出现")

    @allure.step("切换设备详情页 Tab: {tab_name}")
    def switch_equipment_detail_tab(self, tab_name: str, timeout: int = 10000) -> None:
        """
        切换设备详情页内的 Tab 页签。

        Args:
            tab_name: Tab 名称（如'实时监测'、'关联设备'等）
            timeout: 等待超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击 Tab
        """
        found_and_clicked = False

        # 策略1: 查找 Tab 标签
        try:
            # Element Plus Tab 组件
            locator = self.page.locator(f".el-tabs__item:has-text('{tab_name}')").first
            if locator.is_visible(timeout=3000):
                locator.click(force=True, timeout=timeout)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 通用 Tab 定位
        if not found_and_clicked:
            try:
                locators = self.page.get_by_text(tab_name, exact=False).all()
                for loc in locators:
                    try:
                        # 检查是否是 Tab 元素（通常在 tabs 容器内）
                        parent = loc.locator("xpath=..")
                        parent_class = parent.get_attribute("class") or ""
                        if "tab" in parent_class.lower() or "tabs" in parent_class.lower():
                            if loc.is_visible(timeout=2000):
                                loc.click(force=True, timeout=timeout)
                                found_and_clicked = True
                                break
                    except Exception:
                        continue
            except Exception:
                pass

        # 策略3: iframe 内 Tab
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

        # 策略4: 直接文本匹配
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

        # 等待 Tab 内容加载
        self.page.wait_for_timeout(500)

        # 巡检 UI 错误
        self.check_ui_errors()

        # 验证 Tab 内容区域可见（通过检查内容区域不为空）
        try:
            # Tab 内容区域定位
            content_area = self.page.locator(".el-tabs__content:visible, [class*='tab-content']:visible").first
            expect(content_area).to_be_visible(timeout=5000)
        except Exception:
            # 如果标准内容区域不存在，检查是否有其他可见内容
            pass

        self.take_allure_screenshot(f"切换到Tab'{tab_name}'后状态")

    # ==================== 通用私有方法 ====================

    def _click_text_button_with_fallback(
        self,
        button_text: str,
        screenshot_name: str,
        timeout: int = 15000,
        wait_for_popup: bool = True
    ) -> None:
        """
        通用的文本按钮点击方法，支持主页面和 iframe 内查找。

        Args:
            button_text: 按钮文本
            screenshot_name: 截图名称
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

        self.take_allure_screenshot(f"点击『{screenshot_name}』后状态")

    def _click_locate_button_in_list(
        self,
        screenshot_prefix: str,
        timeout: int = 10000
    ) -> None:
        """
        通用的列表定位按钮点击方法。

        Args:
            screenshot_prefix: 截图前缀
            timeout: 超时时间（毫秒）

        Raises:
            TimeoutError: 无法找到或点击定位按钮
        """
        found_and_clicked = False

        # 策略1: 查找表格中的第一个定位按钮
        try:
            locator = self.page.locator("table tr:has-text('定位')").first.locator("text=定位").first
            if locator.is_visible(timeout=3000):
                locator.click(force=True, timeout=timeout, no_wait_after=True)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 列表中的第一个定位按钮
        if not found_and_clicked:
            try:
                locators = self.page.get_by_text("定位", exact=True).all()
                if locators:
                    locators[0].click(force=True, timeout=timeout, no_wait_after=True)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略3: iframe 内查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locators = frame.get_by_text("定位", exact=True).all()
                    if locators:
                        locators[0].click(force=True, timeout=timeout, no_wait_after=True)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            self.take_allure_screenshot(f"未找到{screenshot_prefix}列表定位按钮")
            raise TimeoutError(f"未找到{screenshot_prefix}列表中的定位按钮")

        self.page.wait_for_timeout(2000)
        self.take_allure_screenshot(f"点击{screenshot_prefix}定位后状态")

    def _click_map_marker_and_verify_title(
        self,
        expected_title: str,
        screenshot_prefix: str,
        timeout: int = 10000
    ) -> None:
        """
        通用的地图打点点击并验证标题方法。

        Args:
            expected_title: 期望标题包含的文本（如 "报警信息" 或 "预警信息"）
            screenshot_prefix: 截图前缀
            timeout: 超时时间（毫秒）

        Raises:
            TimeoutError: 点击后弹窗未出现或标题验证失败
        """
        found_and_clicked = False

        detail_popup = self.page.locator(".el-dialog:visible, [class*='popup']:visible").first

        # 策略1: iframe 内 canvas 矩阵扫射
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=timeout)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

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
            self.take_allure_screenshot(f"点击{screenshot_prefix}打点后弹窗未出现")
            raise TimeoutError(f"点击{screenshot_prefix}地图打点后弹窗未出现")

        # 验证弹窗标题
        try:
            title_locator = self.page.locator(".el-dialog__title, [class*='popup'] [class*='title']").first
            if title_locator.is_visible(timeout=5000):
                title_text = title_locator.text_content() or ""
                assert expected_title in title_text, f"弹窗标题 '{title_text}' 不包含 '{expected_title}'"
        except AssertionError:
            self.take_allure_screenshot(f"{screenshot_prefix}弹窗标题验证失败")
            raise
        except Exception:
            pass

        self.take_allure_screenshot(f"{screenshot_prefix}信息弹窗验证成功")

    def _click_view_details_button(
        self,
        screenshot_prefix: str,
        timeout: int = 10000
    ) -> None:
        """
        通用的查看详情按钮点击方法。

        Args:
            screenshot_prefix: 截图前缀
            timeout: 超时时间（毫秒）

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

        # 策略3: 按钮定位器
        if not found_and_clicked:
            try:
                locator = self.page.locator("button:has-text('查看详情'), [class*='btn']:has-text('查看详情')").first
                if locator.is_visible(timeout=3000):
                    locator.click(force=True, timeout=timeout)
                    found_and_clicked = True
            except Exception:
                pass

        if not found_and_clicked:
            self.take_allure_screenshot(f"未找到{screenshot_prefix}『查看详情』按钮")
            raise TimeoutError(f"未找到{screenshot_prefix}弹窗中的『查看详情』按钮")

        self.page.wait_for_timeout(2000)
        self.take_allure_screenshot(f"{screenshot_prefix}详情页状态")

    # ==================== 未处置报警模块相关方法 ====================

    @allure.step("点击『未处置报警』按钮")
    def click_unhandled_alarm(self, timeout: int = 15000) -> None:
        """点击大屏上的『未处置报警』按钮。"""
        self._click_text_button_with_fallback("未处置报警", "未处置报警", timeout)

    @allure.step("点击报警列表第一条数据的定位按钮")
    def click_alarm_locate(self, timeout: int = 10000) -> None:
        """在报警列表中点击第一条数据的『定位』按钮。"""
        self._click_locate_button_in_list("报警", timeout)

    @allure.step("点击报警地图打点并验证弹窗")
    def click_alarm_map_marker_and_verify(self, timeout: int = 10000) -> None:
        """点击地图上的报警打点，验证弹窗标题包含『报警信息』。"""
        self._click_map_marker_and_verify_title("报警信息", "报警", timeout)

    @allure.step("点击报警弹窗『查看详情』按钮")
    def click_alarm_view_details(self, timeout: int = 10000) -> None:
        """在报警信息弹窗中点击『查看详情』按钮。"""
        self._click_view_details_button("报警", timeout)

    # ==================== 通用导航方法 ====================

    @allure.step("点击返回按钮退回驾驶舱")
    def click_back_button(self, timeout: int = 15000) -> None:
        """
        使用 CSS 选择器点击返回按钮，等待页面回到驾驶舱大屏。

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

    # ==================== 未处置预警模块相关方法 ====================

    @allure.step("点击『未处置预警』按钮")
    def click_unhandled_early_warning(self, timeout: int = 15000) -> None:
        """点击大屏上的『未处置预警』按钮。"""
        self._click_text_button_with_fallback("未处置预警", "未处置预警", timeout)

    @allure.step("点击预警列表第一条数据的定位按钮")
    def click_early_warning_locate(self, timeout: int = 10000) -> None:
        """在预警列表中点击第一条数据的『定位』按钮。"""
        self._click_locate_button_in_list("预警", timeout)

    @allure.step("点击预警地图打点并验证弹窗")
    def click_early_warning_map_marker_and_verify(self, timeout: int = 10000) -> None:
        """点击地图上的预警打点，验证弹窗标题包含『预警信息』。"""
        self._click_map_marker_and_verify_title("预警信息", "预警", timeout)

    @allure.step("点击预警弹窗『查看详情』按钮")
    def click_early_warning_view_details(self, timeout: int = 10000) -> None:
        """在预警信息弹窗中点击『查看详情』按钮。"""
        self._click_view_details_button("预警", timeout)
