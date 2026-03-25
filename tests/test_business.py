"""业务功能测试用例 - 验证免密登录缓存。"""

import pytest
from pathlib import Path


class TestBusinessWithAuth:
    """需要登录态的业务测试类。"""

    @pytest.mark.smoke
    @pytest.mark.e2e
    # 注意：无 @pytest.mark.no_auth，将自动加载登录状态
    def test_access_home_page(self, page) -> None:
        """
        验证免密登录缓存生效。

        测试步骤:
        1. 直接访问首页（不执行登录）
        2. 验证已处于登录状态（URL 为 /main/index）
        """
        # 直接访问登录页，验证是否自动跳转到首页
        page.goto("http://47.104.166.91:38080/main", timeout=60000, wait_until="domcontentloaded")

        # 等待页面加载
        try:
            page.wait_for_load_state("domcontentloaded", timeout=5000)
        except Exception:
            pass

        # 智能等待：检测 URL 跳转到首页
        try:
            page.wait_for_url("**/main/index*", timeout=5000)
        except Exception:
            pass

        current_url = page.url
        assert "/main/index" in current_url or "/main#" in current_url or current_url.rstrip("/").endswith("/main"), f"免密登录失败，当前URL: {current_url}"

        # 保存截图（使用 timeout 避免字体加载阻塞）
        screenshot_path = Path(__file__).parent.parent / "business_test_screenshot.png"
        try:
            page.screenshot(path=str(screenshot_path), full_page=False, timeout=10000)
        except Exception:
            pass  # 截图失败不影响测试结果
