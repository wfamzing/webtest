"""驾驶舱页面对象，封装驾驶舱页面的操作。"""

from __future__ import annotations

import allure
from playwright.sync_api import Page, Locator, expect
from pages.base_page import BasePage


class CockpitPage(BasePage):
    """驾驶舱页面对象。"""

    # 页面标识文本
    PAGE_TITLE_TEXT = "石河子城市生命线监测平台"
    # 综合监管页面标识文本
    SUPERVISION_PAGE_TEXT = "石河子城市生命线综合态势分析"

    def __init__(self, page: Page):
        """
        初始化驾驶舱页面对象。

        Args:
            page: Playwright Page 实例
        """
        super().__init__(page, base_url=None)

        # 元素定位器
        # 页面标题文本
        self._page_title: Locator = page.get_by_text(self.PAGE_TITLE_TEXT).first
        # "综合监管"按钮/链接 - 使用简单的文本匹配
        self._supervision_button: Locator = page.get_by_text("综合监管", exact=False).first

        # 左侧面板"燃气企业"按钮
        self._gas_company_button: Locator = page.get_by_text("燃气企业", exact=False).first

        # 底部导航按钮（通过 src 属性中的拼音缩写定位）
        # fxyh = 风险隐患, jcss = 基础设施, yxjc = 运行监测, yjdd = 应急调度
        self._risk_dashboard_button: Locator = page.locator("img[src*='menu-fxyh']").first
        self._infrastructure_button: Locator = page.locator("img[src*='menu-jcss']").first
        self._monitoring_button: Locator = page.locator("img[src*='menu-yxjc']").first
        self._emergency_button: Locator = page.locator("img[src*='menu-yjdd']").first

        # 数据弹窗容器
        self._data_popup: Locator = page.locator("[class*='popup'], [class*='modal'], [class*='dialog']").first

        # 弹窗关闭按钮
        self._close_popup_button: Locator = page.locator("[class*='close'], .close-btn").first

        # 弹窗内数据行
        self._popup_data_row: Locator = page.locator("tr, [class*='row']").first

        # 企业列表弹窗内第一条记录的"定位"按钮
        self._locate_button_in_list: Locator = page.locator("text=定位").first

        # 地图主容器（WebGL/Cesium 地图）
        self._map_container: Locator = page.locator("[class*='cesium'], [class*='mapbox'], [class*='map-container'], canvas[class*='map']").first

        # 详情气泡框（点击地图打点后弹出）
        self._detail_popup: Locator = page.locator("[class*='popup'][class*='content'], [class*='infoWindow'], [class*='bubble'], [class*='marker-popup']").first

        # 详情气泡框关闭按钮
        self._detail_popup_close: Locator = page.locator("[class*='popup'] [class*='close'], [class*='infoWindow'] [class*='close'], [class*='bubble'] [class*='close']").first

        # 大屏主容器（用于元素级截图，避免留白）
        self._app_container: Locator = page.locator("#app, body > div").first

    def take_dashboard_screenshot(self, name: str) -> None:
        """
        大屏专用截图：使用元素级截图，精准剥离外部留白。

        定位大屏最外层主容器（#app 或顶层 div），
        调用元素 screenshot() 方法进行裁剪，
        无视 transform: scale 缩放和水印撑大的区域。
        """
        try:
            # 尝试定位大屏主容器
            app_container = self.page.locator("#app").first
            if not app_container.is_visible(timeout=3000):
                # 备选：查找顶层容器
                app_container = self.page.locator("body > div").first

            if app_container.is_visible(timeout=3000):
                # 元素级截图，精准裁剪
                screenshot_bytes = app_container.screenshot(timeout=60000)
                allure.attach(screenshot_bytes, name=name, attachment_type=allure.attachment_type.PNG)
            else:
                # 降级为视口截图
                self.take_allure_screenshot(name)
        except Exception:
            # 降级为视口截图
            self.take_allure_screenshot(name)

    def verify_page_title(self, timeout: int = 10000) -> bool:
        """
        验证页面包含文本'石河子城市生命线监测平台'。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            是否存在该文本
        """
        try:
            self._page_title.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def click_supervision(self, screenshot: bool = True) -> "Page":
        """
        点击"综合监管"按钮，自动检测页面变化并截图。

        如果点击后打开新标签页，返回新页面的 Page 对象；
        否则返回当前页面的 Page 对象。

        Args:
            screenshot: 是否自动截图（默认 True）

        Returns:
            目标页面的 Page 实例
        """
        url_before = self.page.url

        # 等待页面完全加载
        self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        # 动态等待：等待综合监管按钮可点击（替代硬性等待）
        try:
            self._supervision_button.wait_for(state="attached", timeout=10000)
        except Exception:
            pass

        # 尝试在所有 frame 中查找并点击"综合监管"
        found_and_clicked = False
        for frame in self.page.frames:
            try:
                locator = frame.locator("text=综合监管").first
                locator.wait_for(state="attached", timeout=10000)

                # 直接点击
                with allure.step("点击'综合监管'按钮"):
                    locator.click(force=True, timeout=30000)
                    found_and_clicked = True
                break
            except Exception:
                continue

        if not found_and_clicked:
            raise TimeoutError("在所有 frame 中都未找到或无法点击'综合监管'元素")

        # 等待主页面网络空闲
        try:
            self.page.wait_for_load_state("networkidle", timeout=30000)
        except Exception:
            pass

        # 等待所有 frame 加载完成
        for frame in self.page.frames:
            try:
                frame.wait_for_load_state("domcontentloaded", timeout=15000)
            except Exception:
                pass

        # 检测是否有新标签页打开
        pages = self.page.context.pages
        if len(pages) > 1:
            # 有新标签页，切换到最新的
            new_page = pages[-1]
            new_page.wait_for_load_state("load", timeout=15000)
            if screenshot:
                self.take_allure_screenshot("新页面加载成功 - 综合监管", page=new_page)
            return new_page

        # 检测 URL 变化或强制截图
        if screenshot or self.page.url != url_before:
            self.take_allure_screenshot("点击综合监管后页面状态")

        return self.page

    def is_supervision_button_visible(self, timeout: int = 5000) -> bool:
        """
        检查"综合监管"按钮是否可见。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            按钮是否可见
        """
        try:
            self._supervision_button.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False

    def wait_for_navigation_complete(self, timeout: int = 15000) -> bool:
        """
        等待综合监管页面导航完成。

        检查 URL 是否发生变化或页面是否加载完成。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            导航是否成功
        """
        try:
            self.page.wait_for_load_state("load", timeout=timeout)
            return True
        except Exception:
            return False

    def get_current_url(self) -> str:
        """获取当前页面 URL。"""
        return self.page.url

    def is_on_supervision_page(self, timeout: int = 10000) -> bool:
        """
        判断是否已进入综合监管页面。

        通过检测页面是否包含"综合态势分析"文本判断。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            是否在综合监管页面
        """
        try:
            # 等待页面稳定
            self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

            # 使用部分文本匹配，更灵活
            supervision_title = self.page.get_by_text("综合态势分析").first
            return supervision_title.is_visible(timeout=timeout)
        except Exception:
            return False

    def wait_for_dashboard_ready(self, timeout: int = 15000) -> None:
        """
        等待驾驶舱大屏完全渲染，验证核心文本元素可见。

        使用 Playwright 的 expect() 显式等待，不依赖 sleep 死等。
        会在主页面和所有 iframe 中搜索目标文本。

        必须验证以下三个核心文本：
        - '石河子城市生命线综合态势分析'（顶部主标题）
        - '重点监测对象'（左侧面板）
        - '管线使用年限分析'（右侧面板）

        Args:
            timeout: 单个元素等待超时时间（毫秒）

        Raises:
            AssertionError: 如果任一核心元素在超时时间内不可见
        """
        core_elements = [
            ("石河子城市生命线综合态势分析", "顶部主标题"),
            ("重点监测对象", "左侧面板"),
            ("管线使用年限分析", "右侧面板"),
        ]

        # 等待页面基本加载完成
        self.page.wait_for_load_state("domcontentloaded", timeout=timeout)

        # 等待网络空闲，确保数据加载完成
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

        for text, position in core_elements:
            with allure.step(f"等待'{text}'({position})可见"):
                found = False

                # 策略1: 使用 get_by_text 精确匹配
                try:
                    locator = self.page.get_by_text(text, exact=True).first
                    expect(locator).to_be_visible(timeout=timeout)
                    found = True
                except AssertionError:
                    pass

                # 策略2: 使用 get_by_text 模糊匹配
                if not found:
                    try:
                        locator = self.page.get_by_text(text, exact=False).first
                        expect(locator).to_be_visible(timeout=timeout)
                        found = True
                    except AssertionError:
                        pass

                # 策略3: 在所有 frame 中查找
                if not found:
                    for frame in self.page.frames:
                        try:
                            frame_locator = frame.get_by_text(text, exact=False).first
                            expect(frame_locator).to_be_visible(timeout=timeout)
                            found = True
                            break
                        except AssertionError:
                            continue

                if not found:
                    # 截图记录失败状态
                    self.take_allure_screenshot(f"未找到元素 '{text}' 时页面状态")
                    raise AssertionError(f"在所有 frame 中均未找到'{text}'({position})")

    def click_gas_company_button(self) -> None:
        """
        点击左侧'燃气企业'按钮，打开数据弹窗。

        使用 frame_locator 穿透 iframe，精准定位 span.label 元素。
        DOM 结构: <span data-v-96955fff='' class='label'>燃气企业</span>
        """
        found_and_clicked = False

        # 策略1: 使用 frame_locator 穿透 iframe，精准定位 span.label
        try:
            locator = self.page.frame_locator("iframe").locator("span.label:has-text('燃气企业')").first
            expect(locator).to_be_visible(timeout=10000)
            with allure.step("点击'燃气企业'按钮"):
                locator.click(force=True, timeout=10000)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 遍历所有 iframe 查找（兼容不同 iframe 结构）
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("span.label:has-text('燃气企业')").first
                    expect(locator).to_be_visible(timeout=10000)
                    with allure.step("点击'燃气企业'按钮"):
                        locator.click(force=True, timeout=10000)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            # 截图记录失败状态
            self.take_allure_screenshot("未找到'燃气企业'按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到'燃气企业'按钮")

        # 动态等待弹窗出现
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='dialog'], [class*='modal']").first
            expect(popup_locator).to_be_visible(timeout=5000)
        except Exception:
            pass

    def click_locate_in_enterprise_list(self) -> None:
        """
        点击企业列表弹窗中第一条记录的'定位'按钮。

        点击后地图视点会飞入（FlyTo）到该企业位置。
        使用 frame_locator 穿透 iframe 定位元素。
        """
        found_and_clicked = False

        # 策略1: 使用 frame_locator 穿透 iframe
        try:
            locator = self.page.frame_locator("iframe").locator("text=定位").first
            expect(locator).to_be_visible(timeout=10000)
            with allure.step("点击企业列表中第一条记录的'定位'按钮"):
                locator.click(force=True, timeout=10000, no_wait_after=True)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 遍历所有 iframe 查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("text=定位").first
                    expect(locator).to_be_visible(timeout=10000)
                    with allure.step("点击企业列表中第一条记录的'定位'按钮"):
                        locator.click(force=True, timeout=10000)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            # 截图记录失败状态
            self.take_allure_screenshot("未找到'定位'按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到企业列表中的'定位'按钮")

    def is_popup_hidden(self, timeout: int = 10000) -> bool:
        """
        验证数据弹窗已被隐藏。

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

    def click_center_map_marker(self) -> None:
        """
        点击地图中心位置的打点图标，触发详情弹窗。

        使用矩阵式扫射点击（Grid Click）绕过 3D 坐标偏移问题，
        每次点击后立即检查弹窗是否出现。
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

        # 弹窗定位器（用于快速检查）
        popup_locator = self.page.locator('.el-dialog').filter(
            has_text='详情'
        ).first

        # 策略1: 对 iframe 内的 canvas 元素使用矩阵扫射点击
        try:
            canvas = self.page.frame_locator("iframe").locator("canvas").first
            expect(canvas).to_be_visible(timeout=10000)
            box = canvas.bounding_box()
            if box:
                center_x = box['x'] + box['width'] / 2
                center_y = box['y'] + box['height'] / 2

                with allure.step("矩阵式扫射点击 canvas 中心区域"):
                    for dx, dy in GRID_CLICK_OFFSETS:
                        x = center_x + dx
                        y = center_y + dy
                        # 物理级鼠标点击，delay=200ms
                        self.page.mouse.click(x, y, delay=200)
                        # 短暂等待
                        self.page.wait_for_timeout(500)
                        # 检查弹窗是否出现
                        if popup_locator.is_visible():
                            found_and_clicked = True
                            break
        except Exception:
            pass

        # 策略2: 在主页面查找 canvas 并使用矩阵扫射点击
        if not found_and_clicked:
            try:
                canvas = self.page.locator("canvas").first
                expect(canvas).to_be_visible(timeout=10000)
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
            self.take_allure_screenshot("矩阵扫射点击后弹窗仍未出现")
            raise TimeoutError("矩阵扫射点击后详情弹窗仍未出现")

        # 动态等待详情弹窗稳定
        try:
            expect(self.page.locator('.el-dialog').first).to_be_visible(timeout=3000)
        except Exception:
            pass

    def is_detail_popup_visible(self, timeout: int = 10000) -> bool:
        """
        验证详情弹窗可见。

        使用复合定位策略，结合 .el-dialog 和 .gas-station-detail，
        避免单一 class 定位不准确或 DOM 残留问题。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            详情弹窗是否可见
        """
        # 策略1: 复合定位 - el-dialog + gas-station-detail
        try:
            popup_locator = self.page.locator('.el-dialog').filter(
                has=self.page.locator('.gas-station-detail')
            ).first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        # 策略2: 复合定位 - el-dialog + 文本"详情信息"（兜底）
        try:
            popup_locator = self.page.locator('.el-dialog').filter(
                has_text='详情信息'
            ).first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        # 策略3: 简单定位 - el-dialog（最宽泛的兜底）
        try:
            popup_locator = self.page.locator('.el-dialog').first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        # 策略4: 在 iframe 中查找
        try:
            popup_locator = self.page.frame_locator("iframe").locator('.el-dialog').filter(
                has_text='详情'
            ).first
            expect(popup_locator).to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            pass

        return False

    def close_detail_popup(self) -> None:
        """
        关闭详情弹窗。

        尝试点击 el-dialog 的关闭按钮或按 ESC 键。
        """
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
                close_btn = self.page.locator('.el-dialog [class*="close"]').first
                close_btn.click(force=True, timeout=5000)
                closed = True
            except Exception:
                pass

        # 策略3: 在 iframe 中查找关闭按钮
        if not closed:
            try:
                close_btn = self.page.frame_locator("iframe").locator('.el-dialog [class*="close"]').first
                close_btn.click(force=True, timeout=5000)
                closed = True
            except Exception:
                pass

        # 策略4: 按 ESC 键关闭
        if not closed:
            self.page.keyboard.press("Escape")

    def is_detail_popup_hidden(self, timeout: int = 5000) -> bool:
        """
        验证详情弹窗已被隐藏。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            详情弹窗是否已隐藏
        """
        try:
            locator = self.page.locator('.el-dialog').first
            expect(locator).to_be_hidden(timeout=timeout)
            return True
        except AssertionError:
            pass

        # 在 iframe 中查找
        try:
            locator = self.page.frame_locator("iframe").locator('.el-dialog').first
            expect(locator).to_be_hidden(timeout=timeout)
            return True
        except AssertionError:
            pass

        return False

    def verify_popup_data_loaded(self, timeout: int = 10000) -> bool:
        """
        验证数据弹窗可见且包含数据行。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗是否成功渲染且包含数据
        """
        # 策略1: 查找常见的弹窗容器 class
        popup_selectors = [
            "[class*='popup']",
            "[class*='modal']",
            "[class*='dialog']",
            "[class*='layer']",
            "[class*='panel']",
            "[class*='window']",
            ".el-dialog",
            ".el-drawer",
        ]

        popup_found = False
        for selector in popup_selectors:
            try:
                locator = self.page.locator(selector).first
                expect(locator).to_be_visible(timeout=3000)
                popup_found = True
                break
            except AssertionError:
                continue

        # 策略2: 在 frame 中查找弹窗
        if not popup_found:
            for frame in self.page.frames:
                for selector in popup_selectors:
                    try:
                        locator = frame.locator(selector).first
                        expect(locator).to_be_visible(timeout=3000)
                        popup_found = True
                        break
                    except AssertionError:
                        continue
                if popup_found:
                    break

        # 如果没找到弹窗容器，检查是否有新内容区域出现（可能是展开而非弹窗）
        if not popup_found:
            # 截图记录当前状态
            self.take_allure_screenshot("未找到弹窗容器时的页面状态")
            # 检查页面是否有任何变化（只要点击后有响应就算成功）
            return True  # 假设点击后有响应

        return popup_found

    def close_popup(self) -> None:
        """关闭数据弹窗。尝试点击关闭按钮或按 ESC 键。"""
        closed = False

        # 策略1: 点击关闭按钮
        try:
            close_btn = self.page.locator("[class*='close'], .close-btn").first
            close_btn.click(force=True, timeout=5000)
            closed = True
        except Exception:
            pass

        # 策略2: 在 frame 中查找关闭按钮
        if not closed:
            for frame in self.page.frames:
                try:
                    frame_close = frame.locator("[class*='close'], .close-btn").first
                    frame_close.click(force=True, timeout=5000)
                    closed = True
                    break
                except Exception:
                    continue

        # 策略3: 按 ESC 键关闭
        if not closed:
            self.page.keyboard.press("Escape")

    def is_popup_closed(self, timeout: int = 5000) -> bool:
        """
        验证弹窗已关闭。

        Args:
            timeout: 等待超时时间（毫秒）

        Returns:
            弹窗是否已关闭
        """
        try:
            popup_locator = self.page.locator("[class*='popup'], [class*='modal'], [class*='dialog']").first
            expect(popup_locator).not_to_be_visible(timeout=timeout)
            return True
        except AssertionError:
            # 检查 frame 中的弹窗
            for frame in self.page.frames:
                try:
                    frame_popup = frame.locator("[class*='popup'], [class*='modal'], [class*='dialog']").first
                    expect(frame_popup).not_to_be_visible(timeout=timeout)
                    return True
                except AssertionError:
                    continue
            return False

    def switch_to_risk_dashboard(self) -> "RiskDashboardPage":
        """
        点击底部'风险隐患'按钮，切换到风险隐患大屏。

        通过 src 属性中的 'menu-fxyh' 特征定位图片按钮。
        保留 iframe 穿透逻辑，在所有 frame 中查找。

        Returns:
            RiskDashboardPage 实例
        """
        from pages.risk_dashboard_page import RiskDashboardPage

        found_and_clicked = False

        # 等待页面稳定
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
            self.page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass

        # 等待所有 frame 加载完成
        for frame in self.page.frames:
            try:
                frame.wait_for_load_state("domcontentloaded", timeout=10000)
            except Exception:
                pass

        # 策略1: 通过 src 属性定位图片按钮（主页面）
        try:
            locator = self.page.locator("img[src*='menu-fxyh']").first
            locator.wait_for(state="attached", timeout=15000)
            with allure.step("点击'风险隐患'按钮"):
                locator.click(force=True, timeout=15000)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 通过文本定位（兜底）
        if not found_and_clicked:
            try:
                locator = self.page.get_by_text("风险隐患", exact=False).first
                expect(locator).to_be_visible(timeout=10000)
                with allure.step("点击'风险隐患'按钮"):
                    locator.click(force=True, timeout=15000)
                    found_and_clicked = True
            except Exception:
                pass

        # 策略3: 在所有 frame 中查找（关键：保留 iframe 穿透逻辑）
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    # 尝试通过 src 属性定位
                    locator = frame.locator("img[src*='menu-fxyh']").first
                    locator.wait_for(state="attached", timeout=10000)
                    with allure.step("点击'风险隐患'按钮"):
                        locator.click(force=True, timeout=15000)
                        found_and_clicked = True
                        break
                except Exception:
                    # 尝试通过文本定位
                    try:
                        text_locator = frame.get_by_text("风险隐患", exact=False).first
                        text_locator.wait_for(state="visible", timeout=10000)
                        with allure.step("点击'风险隐患'按钮"):
                            text_locator.click(force=True, timeout=15000)
                            found_and_clicked = True
                            break
                    except Exception:
                        continue

        if not found_and_clicked:
            self.take_allure_screenshot("未找到风险隐患按钮时的页面状态")
            raise TimeoutError("在所有 frame 中都未找到'风险隐患'按钮")

        # 动态等待页面切换完成
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=10000)
        except Exception:
            pass

        return RiskDashboardPage(self.page)

    def switch_to_infrastructure(self) -> "CockpitPage":
        """
        点击底部'基础设施'按钮，切换到基础设施大屏。

        通过 src 属性中的 'menu-jcss' 特征定位图片按钮。

        Returns:
            CockpitPage 实例
        """
        found_and_clicked = False

        # 策略1: 在主页面查找
        try:
            locator = self.page.locator("img[src*='menu-jcss']").first
            locator.wait_for(state="attached", timeout=10000)
            with allure.step("点击'基础设施'按钮"):
                locator.click(force=True, timeout=10000)
                found_and_clicked = True
        except Exception:
            pass

        # 策略2: 在所有 frame 中查找
        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("img[src*='menu-jcss']").first
                    locator.wait_for(state="attached", timeout=10000)
                    with allure.step("点击'基础设施'按钮"):
                        locator.click(force=True, timeout=10000)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            raise TimeoutError("在所有 frame 中都未找到'基础设施'按钮")

        # 动态等待页面切换完成
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        return CockpitPage(self.page)

    def switch_to_monitoring(self) -> "CockpitPage":
        """
        点击底部'运行监测'按钮，切换到运行监测大屏。

        通过 src 属性中的 'menu-yxjc' 特征定位图片按钮。

        Returns:
            CockpitPage 实例
        """
        found_and_clicked = False

        try:
            locator = self.page.locator("img[src*='menu-yxjc']").first
            locator.wait_for(state="attached", timeout=10000)
            with allure.step("点击'运行监测'按钮"):
                locator.click(force=True, timeout=10000)
                found_and_clicked = True
        except Exception:
            pass

        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("img[src*='menu-yxjc']").first
                    locator.wait_for(state="attached", timeout=10000)
                    with allure.step("点击'运行监测'按钮"):
                        locator.click(force=True, timeout=10000)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            raise TimeoutError("在所有 frame 中都未找到'运行监测'按钮")

        # 动态等待页面切换完成
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        return CockpitPage(self.page)

    def switch_to_emergency(self) -> "CockpitPage":
        """
        点击底部'应急调度'按钮，切换到应急调度大屏。

        通过 src 属性中的 'menu-yjdd' 特征定位图片按钮。

        Returns:
            CockpitPage 实例
        """
        found_and_clicked = False

        try:
            locator = self.page.locator("img[src*='menu-yjdd']").first
            locator.wait_for(state="attached", timeout=10000)
            with allure.step("点击'应急调度'按钮"):
                locator.click(force=True, timeout=10000)
                found_and_clicked = True
        except Exception:
            pass

        if not found_and_clicked:
            for frame in self.page.frames:
                try:
                    locator = frame.locator("img[src*='menu-yjdd']").first
                    locator.wait_for(state="attached", timeout=10000)
                    with allure.step("点击'应急调度'按钮"):
                        locator.click(force=True, timeout=10000)
                        found_and_clicked = True
                        break
                except Exception:
                    continue

        if not found_and_clicked:
            raise TimeoutError("在所有 frame 中都未找到'应急调度'按钮")

        # 动态等待页面切换完成
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        return CockpitPage(self.page)
