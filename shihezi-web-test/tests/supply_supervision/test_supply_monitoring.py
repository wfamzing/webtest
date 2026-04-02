"""供水专项驾驶舱监测设备及报警预警测试用例。"""

import allure
import pytest
from playwright.sync_api import Page
from pages.supply_page import SupplyPage


@allure.epic('石河子驾驶舱项目')
@allure.feature('供水专项驾驶舱')
@allure.story('监测设备深度交互')
class TestSupplyMonitoring:
    """供水监测设备及报警预警测试类。"""

    @pytest.mark.smoke
    @pytest.mark.e2e
    @allure.title("供水全链路业务闭环测试")
    @allure.description("验证供水驾驶舱中监测设备模块的深度交互与详情页多 Tab 切换逻辑，以及未处置报警与未处置预警的详情页闭环流程，支持空数据状态动态分支处理")
    def test_supply_monitoring_equipment_and_alarm_warning(
        self,
        page: Page,
        supply_page: SupplyPage
    ) -> None:
        """
        供水监测设备及报警预警闭环测试。

        测试流程（一镜到底）:
        1. 进入供水驾驶舱大屏并验证主标题
        2. 监测设备模块测试：
           - 点击监测设备 -> 点击更多
           - 检查数据状态：有数据则执行定位->打点->Tab遍历；无数据则直接关闭
        3. 未处置报警模块测试：
           - 点击未处置报警
           - 检查数据状态：有数据则执行定位->打点->查看详情->返回；无数据则直接关闭
        4. 未处置预警模块测试：
           - 点击未处置预警
           - 检查数据状态：有数据则执行定位->打点->查看详情；无数据则直接关闭
        """
        tab_list = SupplyPage.MONITORING_EQUIPMENT_TABS

        # ==================== Step 1: 进入供水驾驶舱 ====================
        with allure.step("Step 1: 进入供水专项驾驶舱并验证主标题"):
            supply_page.enter_supply_dashboard()
            current_url = supply_page.get_current_url()
            allure.attach(
                f"当前 URL: {current_url}",
                name="页面URL",
                attachment_type=allure.attachment_type.TEXT
            )

        # ==================== Step 2-3: 监测设备模块测试 ====================
        with allure.step("Step 2: 点击监测设备模块"):
            supply_page.click_monitoring_equipment()

        with allure.step("Step 3: 点击更多按钮"):
            supply_page.click_popup_more_button()

        with allure.step("Step 4: 检查监测设备列表数据状态"):
            has_data = supply_page.has_table_data()
            allure.attach(
                f"监测设备列表数据状态: {'有数据' if has_data else '无数据'}",
                name="数据状态",
                attachment_type=allure.attachment_type.TEXT
            )

        if has_data:
            with allure.step("Step 5: 点击定位按钮"):
                supply_page.click_locate_button()

            with allure.step("Step 6: 点击地图打点进入设备详情页"):
                supply_page.click_map_marker()

            # 遍历所有 Tab 页签
            for idx, tab_name in enumerate(tab_list, start=1):
                with allure.step(f"Step {6 + idx}: 切换到「{tab_name}」Tab"):
                    supply_page.switch_equipment_detail_tab(tab_name)
                    allure.attach(
                        f"Tab '{tab_name}' 切换成功",
                        name=f"Tab切换-{tab_name}",
                        attachment_type=allure.attachment_type.TEXT
                    )

            total_steps = 7 + len(tab_list)
            with allure.step(f"Step {total_steps}: 关闭所有弹窗"):
                supply_page.close_all_popups()
                assert supply_page.is_all_popups_closed(), "所有弹窗未成功关闭"

            supply_page.take_allure_screenshot("监测设备测试完成")
        else:
            with allure.step("Step 5: 无数据，直接关闭弹窗"):
                supply_page.close_all_popups()
                supply_page.take_allure_screenshot("监测设备列表无数据状态")

        # ==================== 未处置报警模块测试 ====================
        supply_page.wait_for_stability()

        with allure.step("Step 6: 点击『未处置报警』按钮"):
            supply_page.click_unhandled_alarm()

        with allure.step("Step 7: 检查报警列表数据状态"):
            has_alarm_data = supply_page.has_table_data()
            allure.attach(
                f"报警列表数据状态: {'有数据' if has_alarm_data else '无数据'}",
                name="数据状态",
                attachment_type=allure.attachment_type.TEXT
            )

        if has_alarm_data:
            with allure.step("Step 8: 点击定位按钮"):
                supply_page.click_locate_button()

            with allure.step("Step 9: 点击地图打点"):
                supply_page.click_map_marker()

            with allure.step("Step 10: 点击查看详情按钮"):
                supply_page.click_view_details()

            with allure.step("Step 11: 验证详情页标题为『报警详情』"):
                supply_page.verify_detail_page_title("报警详情")
                supply_page.take_allure_screenshot("报警详情页状态")

            with allure.step("Step 12: 点击返回按钮返回大屏"):
                supply_page.click_back_button()
        else:
            with allure.step("Step 8: 无数据，直接关闭弹窗"):
                supply_page.close_all_popups()
                supply_page.take_allure_screenshot("报警列表无数据状态")

        # ==================== 未处置预警模块测试 ====================
        supply_page.wait_for_stability()

        with allure.step("Step 13: 点击『未处置预警』按钮"):
            supply_page.click_unhandled_early_warning()

        with allure.step("Step 14: 检查预警列表数据状态"):
            has_warning_data = supply_page.has_table_data()
            allure.attach(
                f"预警列表数据状态: {'有数据' if has_warning_data else '无数据'}",
                name="数据状态",
                attachment_type=allure.attachment_type.TEXT
            )

        if has_warning_data:
            with allure.step("Step 15: 点击定位按钮"):
                supply_page.click_locate_button()

            with allure.step("Step 16: 点击地图打点"):
                supply_page.click_map_marker()

            with allure.step("Step 17: 点击查看详情按钮"):
                supply_page.click_view_details()

            with allure.step("Step 18: 验证详情页标题为『预警详情』"):
                supply_page.verify_detail_page_title("预警详情")
                supply_page.take_allure_screenshot("预警详情页状态")
        else:
            with allure.step("Step 15: 无数据，直接关闭弹窗"):
                supply_page.close_all_popups()
                supply_page.take_allure_screenshot("预警列表无数据状态")

        supply_page.take_allure_screenshot("供水驾驶舱完整测试完成")
