"""pytest 测试固件配置。"""

import os
import pytest
import allure
from pathlib import Path
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from pages.login_page import LoginPage
from pages.workbench_page import WorkbenchPage
from pages.cockpit_page import CockpitPage
from pages.risk_dashboard_page import RiskDashboardPage


# ============ 常量配置 ============
STATE_FILE = Path(__file__).parent.parent / "state.json"
LOGIN_URL = "http://47.104.166.91:38080/main"

# 从环境变量读取凭证，未设置时使用默认值（仅限本地开发）
TEST_CREDENTIALS = {
    "username": os.environ.get("TEST_USERNAME", "admin"),
    "password": os.environ.get("TEST_PASSWORD", "change_me_in_production")
}


# ============ Session 级别 Fixtures ============

@pytest.fixture(scope="session")
def browser_type() -> str:
    """浏览器类型。"""
    return "chromium"


@pytest.fixture(scope="session")
def browser(browser_type: str) -> Browser:
    """
    启动浏览器实例。

    Yields:
        Browser 实例
    """
    with sync_playwright() as p:
        browser_launcher = getattr(p, browser_type)
        browser = browser_launcher.launch(headless=True)
        yield browser
        browser.close()


@pytest.fixture(scope="session", autouse=True)
def storage_state(browser: Browser) -> Path:
    """
    Session 级别的免密登录初始化。

    在所有测试前静默执行一次登录，保存 state.json。

    Yields:
        state.json 文件路径
    """
    # 如果 state.json 已存在且有效，跳过登录
    if STATE_FILE.exists():
        yield STATE_FILE
        return

    # 创建临时 context 执行登录
    context = browser.new_context()
    page = context.new_page()

    try:
        login_page = LoginPage(page)

        # 执行登录
        login_page.goto()
        login_page.wait_for_load(state="domcontentloaded")
        login_page.login(
            username=TEST_CREDENTIALS["username"],
            password=TEST_CREDENTIALS["password"]
        )

        # 等待登录成功
        assert login_page.is_login_successful(timeout=15000), "初始化登录失败"

        # 保存 storage state
        context.storage_state(path=str(STATE_FILE))

    finally:
        page.close()
        context.close()

    yield STATE_FILE


# ============ Context 级别 Fixtures ============

@pytest.fixture
def context(browser: Browser, storage_state: Path, request: pytest.FixtureRequest) -> BrowserContext:
    """
    创建浏览器上下文，根据标记决定是否加载登录状态。

    - 有 @pytest.mark.no_auth 标记: 空白 context（不加载 state.json）
    - 无标记: 加载 state.json 的 context（已登录状态）

    Yields:
        BrowserContext 实例
    """
    # 检查是否有 no_auth 标记
    has_no_auth_marker = request.node.get_closest_marker("no_auth") is not None

    if has_no_auth_marker or not STATE_FILE.exists():
        # 空白 context
        context = browser.new_context()
    else:
        # 加载登录状态
        context = browser.new_context(storage_state=str(STATE_FILE))

    yield context
    context.close()


@pytest.fixture
def page(context: BrowserContext) -> Page:
    """
    从 context 创建页面。

    Yields:
        Page 实例
    """
    page = context.new_page()
    yield page
    page.close()


# ============ 业务 Fixtures ============

@pytest.fixture
def login_page(page: Page) -> LoginPage:
    """
    创建登录页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        LoginPage 实例
    """
    return LoginPage(page)


@pytest.fixture
def test_credentials() -> dict:
    """
    测试账号密码配置。

    Returns:
        包含 username 和 password 的字典
    """
    return TEST_CREDENTIALS.copy()


@pytest.fixture
def workbench_page(page: Page) -> WorkbenchPage:
    """
    创建工作台页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        WorkbenchPage 实例
    """
    return WorkbenchPage(page)


@pytest.fixture
def cockpit_page(page: Page) -> CockpitPage:
    """
    创建驾驶舱页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        CockpitPage 实例
    """
    return CockpitPage(page)


@pytest.fixture
def risk_dashboard_page(page: Page) -> RiskDashboardPage:
    """
    创建风险隐患大屏页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        RiskDashboardPage 实例
    """
    return RiskDashboardPage(page)


# ============ Allure 钩子函数 ============

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    钩子函数：测试失败时自动截图并附加到 Allure 报告。

    捕获当前 context 下所有页面（包括新标签页）的截图。
    """
    outcome = yield
    report = outcome.get_result()

    # 仅在测试调用阶段失败时执行
    if report.when == "call" and report.failed:
        # 获取 page fixture（如果存在）
        if "page" in item.funcargs:
            page = item.funcargs["page"]
            context = page.context

            # 遍历所有打开的页面（包括新标签页）
            for idx, p in enumerate(context.pages):
                try:
                    screenshot = p.screenshot(timeout=5000)
                    allure.attach(
                        screenshot,
                        name=f"失败截图 - 页面{idx + 1}",
                        attachment_type=allure.attachment_type.PNG
                    )
                except Exception:
                    # 截图失败不影响测试结果
                    pass
