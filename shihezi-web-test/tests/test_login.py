"""登录功能测试用例。"""

import pytest
from pathlib import Path
from pages.login_page import LoginPage


class TestLogin:
    """登录测试类。"""

    @pytest.mark.smoke
    @pytest.mark.e2e
    @pytest.mark.no_auth  # 绕过免密缓存，从空白浏览器开始测试
    def test_login_success(self, login_page: LoginPage, test_credentials: dict) -> None:
        """
        正向登录流程测试。

        测试步骤:
        1. 导航到登录页
        2. 等待页面加载完成
        3. 断言页面 title 不为空
        4. 执行完整登录流程（含验证码破解）
        5. 断言登录成功
        6. 保存全屏截图
        """
        # Step 1: 导航到登录页
        login_page.goto()

        # Step 2: 等待页面加载完成
        login_page.wait_for_load(state="domcontentloaded")

        # Step 3: 断言页面 title 不为空
        title = login_page.get_title()
        assert title is not None, "页面标题不应为空"
        assert len(title.strip()) > 0, "页面标题不应为空白字符串"

        # Step 4: 执行完整登录流程
        login_page.login(
            username=test_credentials["username"],
            password=test_credentials["password"]
        )

        # Step 5: 断言登录成功
        is_success = login_page.is_login_successful(timeout=15000)
        if not is_success:
            # 调试: 保存失败截图
            login_page.take_screenshot("login_failed_debug.png")
            # 获取错误信息（如有）
            error_msg = login_page.get_error_message()
            # 获取当前 URL
            current_url = login_page.get_current_url()
            pytest.fail(f"登录失败: {error_msg or '未知错误'}, 当前URL: {current_url}")

        # Step 6: 保存全屏截图
        screenshot_path = Path(__file__).parent.parent / "smoke_test_screenshot.png"
        login_page.take_screenshot(str(screenshot_path))

        # 验证截图文件已创建
        assert screenshot_path.exists(), f"截图文件未创建: {screenshot_path}"
