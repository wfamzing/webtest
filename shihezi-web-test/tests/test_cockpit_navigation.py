"""驾驶舱导航测试用例。"""

import allure
import pytest
from playwright.sync_api import Page
from pages.workbench_page import WorkbenchPage
from pages.cockpit_page import CockpitPage


@allure.epic('石河子驾驶舱项目')
@allure.feature('综合专项驾驶舱')
class TestCockpitNavigation:
    """驾驶舱导航测试类。"""

    @pytest.mark.smoke
    @pytest.mark.e2e
    @allure.story("基础设施")
    @allure.title("工作台 → 驾驶舱 → 综合监管 → 基础设施完整流程")
    @allure.description("验证用户能够从工作台顺利导航到驾驶舱，再进入综合监管模块")
    def test_navigate_to_supervision(
        self,
        page: Page,
        workbench_page: WorkbenchPage
    ) -> None:
        """
        正向流程测试: 工作台 → 驾驶舱 → 综合监管

        测试步骤:
        1. 使用已登录态进入系统首页（工作台）
        2. 点击左上角"驾驶舱"入口
        3. 验证驾驶舱页面包含预期标题文本
        4. 点击"综合监管"按钮
        5. 断言 URL 变化或预期元素出现
        """
        with allure.step("Step 1: 导航到工作台首页"):
            workbench_page.navigate_to_workbench()
            # 手动埋点：工作台首页状态
            workbench_page.take_allure_screenshot("工作台首页")

        with allure.step("Step 2: 验证'驾驶舱'入口可见"):
            assert workbench_page.is_cockpit_entry_visible(timeout=10000), \
                "工作台页面上未找到'驾驶舱'入口"

        with allure.step("Step 3: 点击'驾驶舱'入口，进入驾驶舱"):
            # click_cockpit_entry 内部自动截图：新页面加载成功 - 驾驶舱
            cockpit_page = workbench_page.click_cockpit_entry()
            cockpit = CockpitPage(cockpit_page)

        with allure.step("Step 4: 验证驾驶舱页面标题"):
            assert cockpit.verify_page_title(timeout=15000), \
                f"驾驶舱页面未包含预期标题文本: {CockpitPage.PAGE_TITLE_TEXT}"
            # 手动埋点：驾驶舱页面状态
            cockpit.take_allure_screenshot("驾驶舱页面")

        with allure.step("Step 5: 验证'综合监管'按钮可见"):
            assert cockpit.is_supervision_button_visible(timeout=10000), \
                "驾驶舱页面上未找到'综合监管'按钮"

        with allure.step("Step 6: 点击'综合监管'按钮"):
            # click_supervision 内部自动截图，并返回目标页面
            supervision_page = cockpit.click_supervision(screenshot=True)
            # 如果返回新页面，更新 cockpit 对象
            if supervision_page != cockpit.page:
                cockpit = CockpitPage(supervision_page)

        with allure.step("Step 7: 等待驾驶舱大屏完全渲染"):
            # 使用强断言方法等待核心文本可见，确保大屏完全加载
            cockpit.wait_for_dashboard_ready(timeout=30000)

        with allure.step("Step 8: 驾驶舱大屏完整渲染截图"):
            # 强断言通过后进行截图，确保截图包含完整渲染的大屏
            cockpit.take_allure_screenshot("综合专项-基础设施大屏完整渲染")

        with allure.step("Step 9: 点击底部\'基础设施\'按钮，切换到基础设施大屏"):
            cockpit = cockpit.switch_to_infrastructure()
            # WebGL 地图切换过渡，保留必要等待
            cockpit.page.wait_for_timeout(1500)

        with allure.step("Step 10: 基础设施大屏渲染截图"):
            cockpit.take_allure_screenshot("基础设施大屏")

        with allure.step("Step 11: 点击左侧\'燃气企业\'按钮"):
            cockpit.click_gas_company_button()

        with allure.step("Step 12: 验证数据弹窗成功渲染"):
            assert cockpit.verify_popup_data_loaded(timeout=10000), \
                "数据弹窗未成功渲染或无数据"

        with allure.step("Step 13: 数据弹窗截图"):
            cockpit.take_allure_screenshot("燃气企业数据弹窗渲染成功")

        with allure.step("Step 14: 点击企业列表中第一条记录的'定位'按钮"):
            cockpit.click_locate_in_enterprise_list()

        with allure.step("Step 15: 断言企业列表弹窗已被隐藏"):
            assert cockpit.is_popup_hidden(timeout=5000), \
                "点击定位后企业列表弹窗未成功隐藏"

        with allure.step("Step 16: 等待地图 FlyTo 动画完成"):
            # WebGL 地图相机视点飞入动画，保留必要等待
            cockpit.page.wait_for_timeout(1500)

        with allure.step("Step 17: 基础设施-点击定位后地图视点飞入并居中截图"):
            cockpit.take_allure_screenshot("基础设施-点击定位后地图视点飞入并居中")

        with allure.step("Step 18: 点击地图中心位置的打点图标"):
            cockpit.click_center_map_marker()

        with allure.step("Step 19: 断言详情弹窗成功出现"):
            assert cockpit.is_detail_popup_visible(timeout=10000), \
                "点击地图打点后详情弹窗未成功出现"

        with allure.step("Step 20: 基础设施-点击地图打点弹出详情页截图"):
            cockpit.take_allure_screenshot("基础设施-点击地图打点弹出详情页")

        with allure.step("Step 21: 关闭详情弹窗并断言隐藏"):
            cockpit.close_detail_popup()
            assert cockpit.is_detail_popup_hidden(timeout=5000), \
                "详情弹窗未成功关闭"

    @pytest.mark.smoke
    @allure.story("基础设施")
    @allure.title("验证驾驶舱入口存在")
    @allure.description("验证工作台页面上'驾驶舱'入口正常显示")
    def test_workbench_cockpit_entry_exists(
        self,
        page: Page,
        workbench_page: WorkbenchPage
    ) -> None:
        """
        验证工作台页面上"驾驶舱"入口存在。

        简单冒烟测试，确保关键入口可见。
        """
        with allure.step("导航到工作台"):
            workbench_page.navigate_to_workbench()
            # 手动埋点：工作台页面状态
            workbench_page.take_allure_screenshot("工作台页面")

        with allure.step("验证'驾驶舱'入口可见"):
            assert workbench_page.is_cockpit_entry_visible(timeout=10000), \
                "工作台页面上'驾驶舱'入口不可见"
