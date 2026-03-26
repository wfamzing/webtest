"""风险隐患大屏测试用例 - URL 直飞版本。"""

import allure
import pytest
from playwright.sync_api import Page
from pages.risk_dashboard_page import RiskDashboardPage


@allure.epic('石河子驾驶舱项目')
@allure.feature('综合专项驾驶舱')
class TestRiskDashboard:
    """风险隐患大屏测试类。"""

    @pytest.mark.smoke
    @allure.story("风险隐患")
    @allure.title("风险隐患大屏完整流程测试（直飞版）")
    @allure.description("通过直达 URL 直飞风险隐患大屏，验证风险总数点击、列表定位、地图打点、详情气泡等完整流程")
    def test_risk_dashboard_direct(
        self,
        page: Page
    ) -> None:
        """
        URL 直飞测试: 风险隐患大屏完整流程

        测试步骤:
        1. 直飞风险隐患大屏
        2. 等待大屏 3D 渲染完成
        3. 点击风险总数按钮，打开风险列表弹窗
        4. 点击列表中第一条记录的定位按钮
        5. 验证弹窗隐藏，地图飞入到目标位置
        6. 矩阵式扫射点击地图中心打点
        7. 验证风险详情气泡弹出
        8. 关闭详情气泡
        """
        # 初始化页面对象
        risk_dashboard = RiskDashboardPage(page)

        with allure.step("Step 1: 直飞风险隐患大屏"):
            risk_dashboard.direct_goto_risk()

        with allure.step("Step 2: 等待风险隐患大屏 3D 渲染完成"):
            risk_dashboard.wait_for_risk_dashboard_ready(timeout=30000)
            risk_dashboard.take_allure_screenshot("风险隐患大屏完整渲染截图")

        with allure.step("Step 3: 点击风险总数按钮"):
            risk_dashboard.click_risk_total()

        with allure.step("Step 4: 风险列表弹窗渲染截图"):
            risk_dashboard.take_allure_screenshot("风险列表弹窗渲染成功")

        with allure.step("Step 5: 点击风险列表中第一条记录的'定位'按钮"):
            risk_dashboard.click_locate_in_risk_list()

        with allure.step("Step 6: 断言风险列表弹窗已被隐藏"):
            assert risk_dashboard.is_popup_hidden(timeout=5000), \
                "点击定位后风险列表弹窗未成功隐藏"

        with allure.step("Step 7: 等待地图 FlyTo 动画完成"):
            # WebGL 地图相机动画，保留必要等待
            risk_dashboard.page.wait_for_timeout(1500)

        with allure.step("Step 8: 风险隐患-点击定位后地图视点飞入并居中截图"):
            risk_dashboard.take_allure_screenshot("风险隐患-点击定位后地图视点飞入并居中")

        with allure.step("Step 9: 矩阵式扫射点击地图中心打点"):
            risk_dashboard.click_center_map_marker()

        with allure.step("Step 10: 断言风险详情气泡成功弹出"):
            assert risk_dashboard.is_detail_popup_visible(timeout=10000), \
                "点击地图打点后风险详情气泡未成功弹出"

        with allure.step("Step 11: 风险详情气泡截图"):
            risk_dashboard.take_allure_screenshot("风险隐患-风险详情气泡渲染成功")

        with allure.step("Step 12: 关闭详情气泡并断言隐藏"):
            risk_dashboard.close_detail_popup()
            assert risk_dashboard.is_detail_popup_hidden(timeout=5000), \
                "风险详情气泡未成功关闭"
