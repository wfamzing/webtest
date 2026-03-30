"""燃气专项驾驶舱监测设备模块测试用例。"""

import allure
import pytest
from playwright.sync_api import Page
from pages.gas_page import GasPage


@allure.epic('石河子驾驶舱项目')
@allure.feature('燃气专项驾驶舱')
@allure.story('监测设备深度交互')
class TestGasMonitoringEquipment:
    """监测设备深度交互测试类。"""

    @pytest.mark.smoke
    @pytest.mark.e2e
    @allure.title("监测设备定位及详情页 Tab 遍历测试")
    @allure.description("验证燃气驾驶舱中监测设备模块的深度交互与详情页多 Tab 切换逻辑")
    def test_gas_monitoring_equipment_detail_tab_traversal(
        self,
        page: Page,
        gas_page: GasPage
    ) -> None:
        """
        监测设备定位及详情页 Tab 遍历测试。

        测试步骤:
        1. 进入燃气驾驶舱大屏
        2. 点击中间「监测设备」模块
        3. 点击「更多」按钮展开完整列表
        4. 点击第一条数据的「定位」按钮
        5. 点击地图打点进入设备详情页
        6. 遍历所有 Tab 页签进行切换验证
        7. 关闭所有弹窗恢复初始状态
        """
        tab_list = GasPage.MONITORING_EQUIPMENT_TABS

        with allure.step("Step 1: 进入燃气专项驾驶舱"):
            gas_page.enter_gas_dashboard()
            current_url = gas_page.get_current_url()
            allure.attach(
                f"当前 URL: {current_url}",
                name="页面URL",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Step 2: 点击中间「监测设备」模块"):
            gas_page.click_middle_monitoring_equipment()

        with allure.step("Step 3: 点击「更多」按钮"):
            gas_page.click_popup_more_button()

        with allure.step("Step 4: 点击第一条数据的「定位」按钮"):
            gas_page.click_equipment_list_locate()

        with allure.step("Step 5: 点击地图打点进入设备详情页"):
            gas_page.click_equipment_map_marker()

        # 遍历所有 Tab 页签
        for idx, tab_name in enumerate(tab_list, start=1):
            step_num = 5 + idx

            with allure.step(f"Step {step_num}: 切换到「{tab_name}」Tab"):
                gas_page.switch_equipment_detail_tab(tab_name)
                allure.attach(
                    f"Tab '{tab_name}' 切换成功",
                    name=f"Tab切换-{tab_name}",
                    attachment_type=allure.attachment_type.TEXT
                )

        total_steps = 6 + len(tab_list)
        with allure.step(f"Step {total_steps}: 关闭所有弹窗"):
            gas_page.close_all_popups()
            assert gas_page.is_all_popups_closed(), "所有弹窗未成功关闭"

        gas_page.take_allure_screenshot("监测设备测试完成")
