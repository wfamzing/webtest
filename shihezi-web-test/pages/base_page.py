"""基础页面对象，封装 Playwright Page 的通用操作。"""

from __future__ import annotations

from functools import wraps
from typing import Optional, Callable, List
import allure
from playwright.sync_api import Page, Locator


# UI 错误巡检默认选择器
DEFAULT_ERROR_SELECTORS = [
    ".error-message",
    ".el-message--error",
    ".el-notification__content:has-text('失败')",
    ".el-notification__content:has-text('错误')",
    "[class*='error']",
]


class BasePage:
    """所有页面对象的基类。"""

    def __init__(self, page: Page, base_url: Optional[str] = None):
        """
        初始化页面对象。

        Args:
            page: Playwright Page 实例
            base_url: 页面基础 URL（可选）
        """
        self.page = page
        self.base_url = base_url

    @staticmethod
    def allure_step(step_name: str) -> Callable:
        """
        装饰器：将方法包装在 allure.step 中。

        用法:
            @BasePage.allure_step("点击按钮")
            def click_button(self):
                ...

        Args:
            step_name: 步骤名称

        Returns:
            装饰器函数
        """
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(self, *args, **kwargs):
                with allure.step(step_name):
                    return func(self, *args, **kwargs)
            return wrapper
        return decorator

    def take_allure_screenshot(self, name: str, page: Optional[Page] = None,
                                full_page: bool = False,  # 默认改为 False，避免留白
                                element_locator: Optional[Locator] = None) -> None:
        """
        智能截图并附加到 Allure 报告。

        Args:
            name: 截图名称（将显示在 Allure 报告中）
            page: 目标页面（默认使用 self.page）
            full_page: 是否全屏截图（默认 False，避免 transform: scale 导致的留白）
            element_locator: 元素定位器（优先使用元素级截图，精准裁剪）
        """
        target_page = page or self.page
        try:
            # 先等待页面稳定
            try:
                target_page.wait_for_load_state("domcontentloaded", timeout=5000)
            except Exception:
                pass

            # 优先使用元素级截图（精准裁剪，无视外部留白和水印）
            if element_locator:
                screenshot_bytes = element_locator.screenshot(timeout=60000)
                allure.attach(screenshot_bytes, name=name, attachment_type=allure.attachment_type.PNG)
            else:
                # 视口截图（非全屏，避免留白）
                screenshot_bytes = target_page.screenshot(
                    full_page=False,  # 强制使用视口截图
                    timeout=60000,
                    animations="disabled"
                )
                allure.attach(screenshot_bytes, name=name, attachment_type=allure.attachment_type.PNG)
        except Exception as e:
            # 截图失败时尝试不等待字体直接截图
            try:
                # 尝试只截取视口
                screenshot_bytes = target_page.screenshot(
                    full_page=False,
                    timeout=30000,
                    animations="disabled"
                )
                allure.attach(screenshot_bytes, name=name, attachment_type=allure.attachment_type.PNG)
            except Exception as e2:
                # 最终失败时记录错误
                error_msg = f"截图失败 [{name}]: {str(e2)}"
                allure.attach(error_msg, name=f"截图错误-{name}", attachment_type=allure.attachment_type.TEXT)

    @allure.step("导航到 {url}")
    def goto(self, url: Optional[str] = None, timeout: int = 120000) -> None:
        """
        导航到指定 URL。

        Args:
            url: 目标 URL，若为 None 则使用 base_url
            timeout: 导航超时时间（毫秒）
        """
        target_url = url or self.base_url
        if not target_url:
            raise ValueError("未指定目标 URL")
        self.page.goto(target_url, timeout=timeout, wait_until="domcontentloaded")

    @allure.step("等待页面加载: {state}")
    def wait_for_load(self, state: str = "domcontentloaded", timeout: int = 30000) -> None:
        """
        等待页面加载状态。

        Args:
            state: 加载状态
            timeout: 超时时间（毫秒）
        """
        self.page.wait_for_load_state(state, timeout=timeout)

    @allure.step("获取页面标题")
    def get_title(self) -> str:
        """获取页面标题。"""
        return self.page.title()

    @allure.step("保存截图: {path}")
    def take_screenshot(self, path: str, full_page: bool = True) -> None:
        """
        保存全屏截图到文件。

        Args:
            path: 截图保存路径
            full_page: 是否全屏截图
        """
        self.page.screenshot(path=path, full_page=full_page)

    @allure.step("获取当前页面 URL")
    def get_current_url(self) -> str:
        """获取当前页面 URL。"""
        return self.page.url

    def click_with_screenshot(self, locator: Locator, screenshot: bool = False, step_name: str = "点击元素") -> None:
        """
        智能点击：支持可选截图，并自动检测 URL 变化。

        Args:
            locator: Playwright Locator 实例
            screenshot: 是否强制截图
            step_name: Allure 步骤名称
        """
        with allure.step(step_name):
            url_before = self.page.url
            locator.click()

            # 短暂等待以检测 URL 变化
            self.page.wait_for_timeout(500)
            url_after = self.page.url

            # 如果 URL 变化或强制截图，则自动截图
            if screenshot or url_after != url_before:
                self.take_allure_screenshot(f"点击后页面状态")

    def fill_input(self, locator: Locator, value: str) -> None:
        """
        通用填写方法。

        Args:
            locator: Playwright Locator 实例
            value: 填写的值
        """
        with allure.step(f"填写输入框: {value}"):
            locator.fill(value)

    def click_element(self, locator: Locator) -> None:
        """
        通用点击方法。

        Args:
            locator: Playwright Locator 实例
        """
        with allure.step("点击元素"):
            locator.click()

    @allure.step("UI错误巡检")
    def check_ui_errors(self, error_selectors: Optional[List[str]] = None) -> None:
        """
        UI 层面快速巡检错误文本。

        使用 1ms timeout 防止阻塞主流程，一旦发现错误文本立即报错截屏。

        Args:
            error_selectors: 错误元素选择器列表，默认使用 DEFAULT_ERROR_SELECTORS

        Raises:
            AssertionError: 检测到 UI 错误时抛出
        """
        selectors = error_selectors or DEFAULT_ERROR_SELECTORS

        for selector in selectors:
            try:
                locator = self.page.locator(selector)
                # 使用 count() 快速检查，不阻塞
                count = locator.count()
                if count > 0:
                    # 尝试获取错误文本（1ms timeout 不阻塞）
                    error_text = locator.first.text_content(timeout=1)
                    if error_text and error_text.strip():
                        # 截图留证
                        self.take_allure_screenshot(f"UI错误检测-{selector}")
                        raise AssertionError(f"检测到UI错误: {error_text.strip()}")
            except AssertionError:
                # 重新抛出断言错误
                raise
            except Exception:
                # 超时或其他错误忽略，不阻塞主流程
                pass

    @allure.step("判断表格是否存在数据")
    def has_table_data(self, timeout: int = 5000) -> bool:
        """
        判断当前弹出的列表中是否存在数据行。

        采用增强策略：
        1. 稳定期等待：等待 1 秒让接口数据渲染
        2. 双重校验：行数统计 + 空状态反向验证
        3. 容错重试：timeout 毫秒轮询等待
        4. 调试输出：打印行数和空状态元素数量

        Args:
            timeout: 轮询等待超时时间（毫秒）

        Returns:
            True: 表格有数据
            False: 表格为空或显示空状态提示
        """
        # Step 1: 稳定期等待 - 等待接口数据渲染
        print("[has_table_data] 开始稳定期等待...")
        self.page.wait_for_timeout(1000)

        # 等待 loading 圈消失
        try:
            loading = self.page.locator(".el-loading-mask, .el-loading-spinner, [class*='loading']").first
            if loading.is_visible(timeout=500):
                print("[has_table_data] 检测到 loading，等待消失...")
                from playwright.sync_api import expect
                expect(loading).to_be_hidden(timeout=timeout)
        except Exception:
            pass

        # Step 2: 双重校验机制
        row_count = 0
        empty_count = 0

        # 主页面检测
        try:
            rows = self.page.locator(".el-table__row:visible, table tbody tr:visible")
            row_count = rows.count()
            print(f"[has_table_data] 主页面表格行数: {row_count}")

            if row_count > 0:
                first_row = rows.first
                row_text = first_row.text_content() or ""
                if "暂无数据" not in row_text and "暂无记录" not in row_text:
                    print(f"[has_table_data] 主页面检测到 {row_count} 行有效数据")
                    return True
        except Exception as e:
            print(f"[has_table_data] 主页面行检测异常: {e}")

        # 反向验证空状态
        try:
            empty_block = self.page.locator(".el-table__empty-block, .el-table__empty-text, [class*='empty']")
            empty_count = empty_block.count()
            print(f"[has_table_data] 主页面空状态元素数: {empty_count}")

            if empty_count > 0:
                try:
                    if empty_block.first.is_hidden():
                        print("[has_table_data] 空状态元素已隐藏，判定有数据")
                        return True
                except Exception:
                    pass
        except Exception as e:
            print(f"[has_table_data] 主页面空状态检测异常: {e}")

        # iframe 内检测
        for idx, frame in enumerate(self.page.frames):
            try:
                rows = frame.locator(".el-table__row:visible, table tbody tr:visible")
                frame_row_count = rows.count()
                print(f"[has_table_data] iframe[{idx}] 表格行数: {frame_row_count}")

                if frame_row_count > 0:
                    first_row = rows.first
                    row_text = first_row.text_content() or ""
                    if "暂无数据" not in row_text and "暂无记录" not in row_text:
                        print(f"[has_table_data] iframe[{idx}] 检测到 {frame_row_count} 行有效数据")
                        return True

                empty_block = frame.locator(".el-table__empty-block, .el-table__empty-text, [class*='empty']")
                frame_empty_count = empty_block.count()
                print(f"[has_table_data] iframe[{idx}] 空状态元素数: {frame_empty_count}")

                if frame_empty_count > 0:
                    try:
                        if empty_block.first.is_hidden():
                            print(f"[has_table_data] iframe[{idx}] 空状态元素已隐藏，判定有数据")
                            return True
                    except Exception:
                        pass
            except Exception as e:
                print(f"[has_table_data] iframe[{idx}] 检测异常: {e}")

        # Step 3: 容错重试 - 轮询等待数据出现
        print(f"[has_table_data] 首次检测无数据，启动 {timeout}ms 轮询重试...")
        retry_start = self.page.evaluate("Date.now()")

        while True:
            elapsed = self.page.evaluate("Date.now()") - retry_start
            if elapsed >= timeout:
                break

            self.page.wait_for_timeout(500)

            try:
                rows = self.page.locator(".el-table__row:visible, table tbody tr:visible")
                row_count = rows.count()
                if row_count > 0:
                    print(f"[has_table_data] 轮询检测到 {row_count} 行数据，耗时 {elapsed}ms")
                    return True
            except Exception:
                pass

            for frame in self.page.frames:
                try:
                    rows = frame.locator(".el-table__row:visible, table tbody tr:visible")
                    if rows.count() > 0:
                        print(f"[has_table_data] 轮询 iframe 检测到数据，耗时 {elapsed}ms")
                        return True
                except Exception:
                    continue

        # Step 4: 最终检测
        print("[has_table_data] 轮询结束，执行最终检测...")
        try:
            empty_text = self.page.locator("text=暂无数据, text=暂无记录, text=无数据").first
            if empty_text.is_visible(timeout=500):
                print("[has_table_data] 最终检测：发现空状态文本，判定无数据")
                return False
        except Exception:
            pass

        print(f"[has_table_data] 最终判定：无数据 (行数={row_count}, 空状态={empty_count})")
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
