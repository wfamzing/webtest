"""pytest 测试固件配置。"""

import os
import re
import logging
import time
from pathlib import Path
from typing import List

import pytest
import allure
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page, ConsoleMessage, Request

from pages.login_page import LoginPage
from pages.workbench_page import WorkbenchPage
from pages.cockpit_page import CockpitPage
from pages.risk_dashboard_page import RiskDashboardPage
from pages.emergency_page import EmergencyPage
from pages.gas_page import GasPage
from pages.heat_page import HeatPage
from pages.supply_page import SupplyPage
from pages.drainage_page import DrainagePage


def _load_env_file(env_path: Path) -> None:
    """手动加载 .env 文件到环境变量。"""
    if not env_path.exists():
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                if key and key not in os.environ:
                    os.environ[key] = value


# 加载 .env 文件
_env_file = Path(__file__).parent.parent / ".env"
_load_env_file(_env_file)


# ============ 常量配置 ============
STATE_FILE = Path(__file__).parent.parent / "state.json"
LOGIN_URL = "http://47.104.166.91:38080/main"

# 凭证有效期（秒）
# - JWT 有 exp 字段时：使用 Token 真实过期时间
# - JWT 无 exp 字段时：使用文件修改时间 + 此安全余量
STATE_VALIDITY_SECONDS = 6 * 60 * 60  # 6 小时（安全余量）
STATE_VALIDITY_FALLBACK_SECONDS = 2 * 60 * 60  # 2 小时（JWT 无 exp 时的保守值）

# 从环境变量读取凭证（必须在环境变量或 .env 文件中配置）
# 不再提供默认值，避免凭证泄露到源码
_required_vars = ["TEST_USERNAME", "TEST_PASSWORD"]
_missing_vars = [v for v in _required_vars if v not in os.environ]
if _missing_vars:
    raise EnvironmentError(
        f"缺少必需的环境变量: {', '.join(_missing_vars)}。"
        f"请设置环境变量或创建 .env 文件。"
    )

TEST_CREDENTIALS = {
    "username": os.environ["TEST_USERNAME"],
    "password": os.environ["TEST_PASSWORD"]
}


# ============ 错误过滤配置 ============

# 忽略不影响业务的常规控制台错误关键词
IGNORED_CONSOLE_ERRORS: List[str] = [
    'ResizeObserver',
    'favicon.ico',
    'WebGL warning',
    'WebSocket connection failed',
    'chrome-extension://',
    'Non-Error promise rejection',
    'net::ERR_INSECURE_RESPONSE',
    'DevTools failed to load',
    'SourceMap error',
    'tianditu',  # 天地图瓦片服务，网络波动不影响核心业务
    'deviceVendorName',  # Vue 响应式错误，不影响业务
]

# 忽略的请求失败模式（静态资源）
IGNORED_REQUEST_PATTERNS: List[str] = [
    '.png',
    '.jpg',
    '.jpeg',
    '.gif',
    '.svg',
    '.woff',
    '.woff2',
    '.ttf',
    '.eot',
    '.css',
]

# 忽略的第三方域名（统计/广告/插件）
IGNORED_DOMAINS: List[str] = [
    'google-analytics.com',
    'googletagmanager.com',
    'facebook.com',
    'analytics.',
    'tracker.',
    'doubleclick.net',
    'tianditu.gov.cn',  # 天地图瓦片服务，网络波动不影响核心业务
]


# ============ 页面错误监控器 ============

class PageErrorMonitor:
    """
    页面错误监控器，支持智能过滤。

    监听 Console Error 和 Request Failed 事件，
    通过关键词和域名过滤，只保留真正的业务错误。
    """

    def __init__(self, page: Page):
        self.page = page
        self.errors: List[str] = []

    def _get_current_domain(self) -> str:
        """获取当前页面的域名。"""
        try:
            url = self.page.url
            if not url or url == 'about:blank':
                return ''
            # 提取域名
            match = re.match(r'https?://([^/]+)', url)
            return match.group(1) if match else ''
        except (AttributeError, RuntimeError) as e:
            logging.debug(f"获取域名失败: {e}")
            return ''

    def _is_business_domain(self, url: str) -> bool:
        """
        检查是否为业务核心域名。

        Args:
            url: 请求 URL

        Returns:
            True 表示业务域名，False 表示第三方域名
        """
        if not url:
            return False

        # 检查是否在忽略列表中
        for ignored in IGNORED_DOMAINS:
            if ignored in url:
                return False

        # 检查是否与当前页面同域
        current_domain = self._get_current_domain()
        if current_domain and current_domain in url:
            return True

        # 默认认为是业务请求
        return True

    def _should_ignore_console(self, msg: str) -> bool:
        """
        检查是否应忽略该控制台消息。

        Args:
            msg: 控制台消息文本

        Returns:
            True 表示忽略，False 表示保留
        """
        if not msg:
            return True

        for ignored in IGNORED_CONSOLE_ERRORS:
            if ignored.lower() in msg.lower():
                return True

        return False

    def on_console_error(self, msg: ConsoleMessage) -> None:
        """
        控制台错误处理器。

        只处理 error 级别消息，且经过过滤。
        """
        if msg.type != 'error':
            return

        text = msg.text or ''

        if self._should_ignore_console(text):
            return

        error_info = f"[Console Error] {text}"
        if msg.location:
            error_info += f" ({msg.location})"

        self.errors.append(error_info)

    def on_request_failed(self, request: Request) -> None:
        """
        请求失败处理器。

        只处理业务域名的请求失败。
        """
        url = request.url or ''

        # 过滤非业务域名
        if not self._is_business_domain(url):
            return

        # 过滤静态资源
        for pattern in IGNORED_REQUEST_PATTERNS:
            if pattern in url.lower():
                return

        failure = request.failure
        error_info = f"[Request Failed] {url}"
        if failure:
            error_info += f" - {failure}"

        self.errors.append(error_info)

    def raise_if_has_errors(self) -> None:
        """
        如有未处理的错误，则截图并抛出异常。
        """
        if not self.errors:
            return

        # 附加错误日志到 Allure
        error_log = "\n".join(self.errors)
        allure.attach(
            error_log,
            name="检测到的错误日志",
            attachment_type=allure.attachment_type.TEXT
        )

        # 截图留证
        try:
            screenshot = self.page.screenshot(timeout=5000)
            allure.attach(
                screenshot,
                name="错误发生时截图",
                attachment_type=allure.attachment_type.PNG
            )
        except Exception:
            pass

        # 抛出异常中止测试
        raise AssertionError(f"检测到 {len(self.errors)} 个未过滤的错误:\n{error_log}")


# ============ 凭证时效检测与刷新 ============

import base64
import json


def _get_jwt_expiry(token: str) -> float:
    """
    从 JWT Token 解析过期时间戳。

    Args:
        token: JWT Token 字符串

    Returns:
        过期时间戳（秒），解析失败返回 0
    """
    try:
        payload = token.split('.')[1]
        # 补齐 base64 padding
        payload += '=' * (4 - len(payload) % 4)
        data = json.loads(base64.urlsafe_b64decode(payload))
        return data.get('exp', 0)
    except Exception:
        return 0


def _extract_token_from_state(state_file: Path) -> str | None:
    """
    从 state.json 中提取 JWT Token。

    Args:
        state_file: state.json 文件路径

    Returns:
        Token 字符串，提取失败返回 None
    """
    try:
        with open(state_file, 'r', encoding='utf-8') as f:
            state = json.load(f)

        # 从 localStorage 中查找 Admin-Token
        for origin in state.get('origins', []):
            for item in origin.get('localStorage', []):
                if item.get('name') == 'Admin-Token':
                    return item.get('value')
        return None
    except Exception:
        return None


def _is_state_valid(state_file: Path) -> bool:
    """
    检查 storage state 是否有效。

    判断逻辑：
    1. 文件不存在 → 无效
    2. 解析 JWT Token：
       - 有 exp 字段 → 使用真实过期时间
       - 无 exp 字段 → 使用保守的 2 小时有效期
    3. 已过期 → 无效

    Args:
        state_file: state.json 文件路径

    Returns:
        True 表示有效，False 表示需要刷新
    """
    if not state_file.exists():
        logging.info("[凭证检测] state.json 不存在，需要刷新")
        return False

    # 获取文件修改时间
    file_mtime = state_file.stat().st_mtime
    current_time = time.time()
    age_seconds = current_time - file_mtime
    age_hours = age_seconds / 3600

    # 尝试从 JWT Token 获取过期时间
    token = _extract_token_from_state(state_file)
    if token:
        expiry_ts = _get_jwt_expiry(token)

        if expiry_ts > 0:
            # JWT 有 exp 字段，使用真实过期时间
            remaining_seconds = expiry_ts - current_time
            remaining_hours = remaining_seconds / 3600

            if remaining_seconds <= 0:
                logging.info("[凭证检测] JWT Token 已过期，需要刷新")
                return False

            logging.info(f"[凭证检测] JWT Token 有效（剩余 {remaining_hours:.1f} 小时）")
            return True
        else:
            # JWT 无 exp 字段，使用保守的 2 小时有效期
            if age_seconds >= STATE_VALIDITY_FALLBACK_SECONDS:
                logging.info(f"[凭证检测] state.json 已过期（{age_hours:.1f} 小时，JWT 无 exp 字段），需要刷新")
                return False

            logging.info(f"[凭证检测] state.json 有效（{age_hours:.1f} 小时，JWT 无 exp 字段使用 2 小时限制）")
            return True

    # 无法提取 Token，使用 6 小时有效期
    if age_seconds >= STATE_VALIDITY_SECONDS:
        logging.info(f"[凭证检测] state.json 已过期（{age_hours:.1f} 小时），需要刷新")
        return False

    logging.info(f"[凭证检测] state.json 有效（已存在 {age_hours:.1f} 小时）")
    return True


def _refresh_storage_state(browser: Browser, state_file: Path) -> None:
    """
    执行登录并刷新 storage state 文件。

    复用现有 LoginPage 登录逻辑（含 ddddocr 验证码破解）。

    Args:
        browser: Browser 实例
        state_file: state.json 保存路径

    Raises:
        RuntimeError: 登录失败时抛出
    """
    logging.info("[凭证刷新] 开始执行登录...")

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
        if not login_page.is_login_successful(timeout=15000):
            raise RuntimeError("凭证刷新登录失败")

        # 保存 storage state
        context.storage_state(path=str(state_file))
        logging.info(f"[凭证刷新] 成功刷新 state.json")

    except Exception as e:
        logging.error(f"[凭证刷新] 登录失败: {e}")
        raise RuntimeError(f"凭证刷新失败: {e}")

    finally:
        page.close()
        context.close()


# ============ Session 级别 Fixtures ============

@pytest.fixture(scope="session")
def browser_type() -> str:
    """浏览器类型。"""
    return "chromium"


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type: str) -> List[str]:
    """
    浏览器启动参数 - 动态 GPU 硬件加速策略。

    本地环境：强制启用 GPU 硬件加速，避免 headless_shell 吃满 CPU。
    CI 环境：保持默认无头参数，确保流水线安全。
    """
    is_ci = os.environ.get("CI")

    if is_ci:
        # CI 环境：使用 Playwright 默认参数
        return []

    # 本地环境：强制 GPU 硬件加速
    return [
        "--headless=new",
        "--ignore-gpu-blocklist",
        "--enable-gpu",
        "--enable-webgl",
        "--disable-software-rasterizer",
    ]


@pytest.fixture(scope="session")
def browser(browser_type: str, browser_type_launch_args: List[str]) -> Browser:
    """
    启动浏览器实例。

    Yields:
        Browser 实例
    """
    with sync_playwright() as p:
        browser_launcher = getattr(p, browser_type)
        browser = browser_launcher.launch(
            headless=True,
            args=browser_type_launch_args
        )
        yield browser
        browser.close()


@pytest.fixture(scope="session", autouse=True)
def storage_state(browser: Browser) -> Path:
    """
    Session 级别的免密登录初始化（增强版）。

    主动防御机制：
    1. 检查 state.json 时效性（默认 10 小时）
    2. 过期或不存在时自动刷新凭证
    3. 刷新失败时抛出异常中止测试

    Yields:
        state.json 文件路径
    """
    # 检查凭证时效性
    if _is_state_valid(STATE_FILE):
        yield STATE_FILE
        return

    # 凭证过期或不存在，执行刷新
    _refresh_storage_state(browser, STATE_FILE)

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
    从 context 创建页面，并注册错误监听器。

    Yields:
        Page 实例
    """
    page = context.new_page()

    # 创建错误监控器并注册监听器
    monitor = PageErrorMonitor(page)
    page.on('console', monitor.on_console_error)
    page.on('requestfailed', monitor.on_request_failed)

    yield page

    # 测试结束时检查是否有未处理的错误
    monitor.raise_if_has_errors()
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


@pytest.fixture
def emergency_page(page: Page) -> EmergencyPage:
    """
    创建应急调度大屏页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        EmergencyPage 实例
    """
    return EmergencyPage(page)


@pytest.fixture
def gas_page(page: Page) -> GasPage:
    """
    创建燃气专项驾驶舱页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        GasPage 实例
    """
    return GasPage(page)


@pytest.fixture
def heat_page(page: Page) -> HeatPage:
    """
    创建热力专项驾驶舱页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        HeatPage 实例
    """
    return HeatPage(page)


@pytest.fixture
def supply_page(page: Page) -> SupplyPage:
    """
    创建供水专项驾驶舱页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        SupplyPage 实例
    """
    return SupplyPage(page)


@pytest.fixture
def drainage_page(page: Page) -> DrainagePage:
    """
    创建排水专项驾驶舱页面对象实例。

    Args:
        page: Playwright Page 实例

    Returns:
        DrainagePage 实例
    """
    return DrainagePage(page)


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
