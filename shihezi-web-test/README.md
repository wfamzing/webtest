# 石河子市城市生命线工程 - UI 自动化测试

## 项目简介

本项目是针对**石河子市城市生命线工程**的 UI 自动化测试工程，采用 Page Object Model (POM) 分层架构，覆盖综合专项驾驶舱核心业务场景。

**测试覆盖模块：**
- 综合专项驾驶舱 - 基础设施大屏
- 综合专项驾驶舱 - 风险隐患大屏
- 综合专项驾驶舱 - 应急调度大屏
- 综合专项驾驶舱 - 运行监测大屏
- 燃气专项驾驶舱 - 基础数据模块
- 燃气专项驾驶舱 - 监测设备深度交互
- 热力专项驾驶舱 - 监测设备及报警预警闭环
- 供水专项驾驶舱 - 监测设备及报警预警闭环
- 排水专项驾驶舱 - 监测设备及报警预警闭环

## 技术栈

| 组件 | 版本 | 说明 |
|------|------|------|
| Python | 3.x | 编程语言 |
| Pytest | 8.3.3 | 测试框架 |
| Playwright | 1.49.0 | 浏览器自动化 |
| pytest-playwright | 0.5.2 | Playwright pytest 插件 |
| allure-pytest | 2.13.0+ | 测试报告 |
| ddddocr | 1.6.0+ | 验证码 OCR 识别 |
| python-dotenv | 1.0.0+ | 环境变量管理 |

## 目录结构

```
shihezi-web-test/
├── pages/                          # Page Object Model 层
│   ├── __init__.py
│   ├── base_page.py               # 基础页面工具类（截图、导航）
│   ├── dashboard_page.py          # 通用驾驶舱基类（供水/排水/燃气/热力共用）
│   ├── login_page.py              # 登录页 + ddddocr 验证码识别
│   ├── workbench_page.py          # 工作台页面操作
│   ├── cockpit_page.py            # 驾驶舱页面
│   ├── risk_dashboard_page.py     # 风险隐患大屏页面
│   ├── emergency_page.py          # 应急调度大屏页面
│   ├── monitor_page.py            # 运行监测大屏页面
│   ├── gas_page.py                # 燃气专项驾驶舱页面
│   ├── heat_page.py               # 热力专项驾驶舱页面
│   ├── supply_page.py             # 供水专项驾驶舱页面
│   └── drainage_page.py           # 排水专项驾驶舱页面
│
├── tests/                          # 测试用例层
│   ├── __init__.py
│   ├── conftest.py                # Pytest fixtures、存储状态、失败钩子
│   ├── test_login.py              # 登录流程测试
│   ├── test_business.py           # 业务验证测试
│   ├── comprehensive_supervision/ # 综合专项驾驶舱测试
│   │   ├── __init__.py
│   │   ├── test_cockpit_navigation.py  # 驾驶舱导航测试
│   │   ├── test_risk_dashboard.py      # 风险隐患大屏测试
│   │   ├── test_emergency_dispatch.py  # 应急调度大屏测试
│   │   └── test_operation_monitor.py   # 运行监测大屏测试
│   └── gas_supervision/           # 燃气专项驾驶舱测试
│       ├── __init__.py
│       ├── test_gas_basic_data.py      # 基础数据模块遍历测试
│       └── test_gas_monitoring_equipment.py  # 监测设备深度交互测试
│   └── heat_supervision/           # 热力专项驾驶舱测试
│       ├── __init__.py
│       └── test_heat_monitoring.py     # 监测设备及报警预警闭环测试
│   └── supply_supervision/           # 供水专项驾驶舱测试
│       ├── __init__.py
│       └── test_supply_monitoring.py     # 监测设备及报警预警闭环测试
│   └── drainage_supervision/           # 排水专项驾驶舱测试
│       ├── __init__.py
│       └── test_drainage_monitoring.py     # 监测设备及报警预警闭环测试
│
├── pytest.ini                      # Pytest 配置文件
├── requirements.txt                # 项目依赖
├── .env.example                    # 环境变量配置示例
├── .gitignore                      # Git 忽略规则
├── CLAUDE.md                       # 项目开发规范
└── README.md                       # 项目说明文档
```

**分层说明：**
- `pages/` - 存放元素定位器和页面操作方法，与业务逻辑解耦
- `tests/` - 存放测试用例，包含业务断言和测试逻辑

## 环境搭建

### 快速启动（首次运行）

```bash
# 一键安装依赖、浏览器并运行测试
pip install -r requirements.txt && playwright install && pytest
```

### 1. 创建虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python -m venv venv
source venv/bin/activate
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 安装 Playwright 浏览器

```bash
playwright install
```

### 4. 配置环境变量

创建 `.env` 文件，参考 `.env.example`：

```bash
# 测试账号配置
TEST_USERNAME=your_username
TEST_PASSWORD=your_password
```

> **注意：** `.env` 文件已配置在 `.gitignore` 中，不会提交到 Git 仓库。

## 测试执行

### 运行全部测试

```bash
pytest
```

### 运行指定标记

```bash
# 运行冒烟测试
pytest -m smoke

# 运行端到端测试
pytest -m e2e

# 跳过认证状态（全新浏览器上下文）
pytest -m no_auth
```

### 运行指定文件

```bash
pytest tests/test_login.py
pytest tests/comprehensive_supervision/test_emergency_dispatch.py
```

### 详细输出

```bash
pytest -v --tb=long
```

## 报告查看

测试运行后会自动生成 Allure 数据到 `./allure-results` 目录。

### 启动报告服务

```bash
allure serve ./allure-results
```

报告将在浏览器中自动打开，展示详细的测试步骤、截图和断言结果。

> **注意：** `allure-results/` 和 `allure-report/` 已配置在 `.gitignore` 中，不会提交到 Git 仓库。

## 开发规范（重点）

### 1. Allure 三级标签规范

每个测试用例**必须**包含完整的三级标签：

```python
@allure.epic('石河子驾驶舱项目')      # 项目级
@allure.feature('综合专项驾驶舱')      # 模块级
@allure.story("应急调度")             # 功能级
@allure.title("测试用例标题")
def test_example():
    ...
```

**标签层级说明：**
| 层级 | 标签 | 示例 |
|------|------|------|
| Epic | 项目名称 | 石河子驾驶舱项目 |
| Feature | 业务模块 | 综合专项驾驶舱 |
| Story | 功能点 | 基础设施、风险隐患、应急调度、运行监测 |

### 2. 等待策略（禁止 time.sleep）

**绝对禁止**使用 `time.sleep()` 硬等待。

```python
# 错误示例 - 硬等待
import time
time.sleep(3)  # 禁止使用

# 正确示例 - 显式等待
from playwright.sync_api import expect
expect(locator).to_be_visible(timeout=10000)

# 正确示例 - 页面加载等待
page.wait_for_load_state("networkidle")
```

**例外情况：** 仅 WebGL/3D 地图动画允许使用 `page.wait_for_timeout()`，需在代码注释中说明原因。

### 3. POM 分层原则

严格遵循分层架构，**禁止混用**：

| 层级 | 目录 | 职责 | 禁止事项 |
|------|------|------|----------|
| Page 层 | `pages/` | 元素定位、页面操作 | 禁止写业务断言 |
| Test 层 | `tests/` | 业务逻辑、断言验证 | 禁止直接定位元素 |

```python
# Page 层示例 (pages/emergency_page.py)
class EmergencyPage(BasePage):
    DIRECT_URL = "/dashboard/overall/emergency/index"

    def Maps(self, timeout: int = 120000) -> None:
        """直飞应急调度大屏页面。"""
        self.page.goto(self.DIRECT_URL)

# Test 层示例 (tests/comprehensive_supervision/test_emergency_dispatch.py)
def test_emergency_resource_popup_traversal(page: Page, emergency_page: EmergencyPage):
    emergency_page.Maps()
    # 业务断言在测试层
    assert emergency_page.is_popup_visible()
```

### 4. URL 直飞提速策略

大屏测试应使用**直达 URL** 跳过不必要的 UI 导航：

```python
class EmergencyPage(BasePage):
    # 定义直达 URL 常量
    DIRECT_URL = "/dashboard/overall/emergency/index"

    def Maps(self):
        """直飞应急调度大屏，省略前置 UI 点击流程。"""
        self.page.goto(self.DIRECT_URL)
```

**优势：**
- 减少测试时间 50%+
- 降低 UI 导航失败风险
- 提高测试稳定性

### 5. 截图规范

| 类型 | 触发方式 | 说明 |
|------|----------|------|
| 手动埋点 | `page.take_allure_screenshot("描述")` | 关键业务节点必须调用 |
| 自动触发 | `click(screenshot=True)` | 所有 click 操作自动截图 |
| 失败保底 | `conftest.py` hook | 测试失败自动截图 |

```python
# 关键节点手动截图
emergency_page.take_allure_screenshot("应急调度大屏完整渲染截图")

# 失败自动截图（已配置在 conftest.py）
@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    # 失败时自动截图...
```

## 存储状态（免登录）

项目使用 Playwright Storage State 实现会话复用：

```python
# conftest.py 中的 fixture
@pytest.fixture(scope="session")
def storage_state():
    """会话级存储状态，一次登录全局复用。"""
    ...
```

- 首次运行自动登录并保存状态到 `state.json`
- 后续测试复用登录状态，跳过登录流程
- 独立登录测试使用 `@pytest.mark.no_auth` 标记隔离

## 测试标记

| 标记 | 说明 | 使用场景 |
|------|------|----------|
| `@pytest.mark.smoke` | 冒烟测试 | 核心功能验证 |
| `@pytest.mark.e2e` | 端到端测试 | 完整业务流程 |
| `@pytest.mark.no_auth` | 跳过认证 | 登录流程测试 |

## 测试用例统计

| 模块 | 用例数 | 状态 |
|------|--------|------|
| 登录流程 | 1 | ✅ |
| 业务验证 | 1 | ✅ |
| 驾驶舱导航 | 2 | ✅ |
| 风险隐患大屏 | 1 | ✅ |
| 应急调度大屏 | 1 | ✅ |
| 运行监测大屏 | 1 | ✅ |
| 燃气基础数据模块 | 1 | ✅ |
| 燃气监测设备交互 | 1 | ✅ |
| 热力监测设备及报警预警 | 1 | ✅ |
| 供水监测设备及报警预警 | 1 | ✅ |
| 排水监测设备及报警预警 | 1 | ✅ |
| **总计** | **12** | **全部通过** |

## 许可证

内部项目，仅供团队使用。
