"""运行监测大屏测试用例 - 未处置报警与未处置预警全链路测试。"""

import allure
import pytest
from playwright.sync_api import Page
from pages.monitor_page import MonitorPage


@allure.epic('石河子驾驶舱项目')
@allure.feature('综合专项驾驶舱')
class TestOperationMonitor:
    """运行监测大屏测试类。"""

    @pytest.mark.smoke
    @allure.story("运行监测")
    @allure.title("未处置报警与未处置预警全链路测试")
    @allure.description("直飞运行监测大屏，依次验证未处置报警、未处置预警的完整流程")
    def test_unhandled_alarm_and_early_warning_flow(
        self,
        page: Page
    ) -> None:
        """
        未处置报警与未处置预警全链路测试

        测试步骤（第一部分 - 未处置报警）:
        1. 直飞运行监测大屏
        2. 等待大屏 3D 渲染完成
        3. 点击未处置报警按钮，打开报警列表弹窗
        4. 点击列表中第一条记录的定位按钮
        5. 等待地图 FlyTo 动画完成
        6. 矩阵式扫射点击地图中心打点
        7. 在报警信息弹窗中点击查看详情
        8. 断言详情页标题为『报警详情』

        测试步骤（第二部分 - 未处置预警）:
        9. 点击返回按钮，回到运行监测主大屏
        10. 等待页面切换完成
        11. 点击未处置预警按钮，打开预警列表弹窗
        12. 点击列表中第一条记录的定位按钮（no_wait_after=True）
        13. 等待地图 FlyTo 动画完成
        14. 矩阵式扫射点击预警地图打点
        15. 断言预警信息弹窗标题为『预警信息』
        16. 在预警信息弹窗中点击查看详情
        """
        # 初始化页面对象
        monitor_page = MonitorPage(page)

        # ============ 第一部分：未处置报警流程 ============

        with allure.step("Step 1: 直飞运行监测大屏"):
            monitor_page.navigate()

        with allure.step("Step 2: 等待运行监测大屏 3D 渲染完成"):
            monitor_page.wait_for_dashboard_ready(timeout=30000)
            monitor_page.take_allure_screenshot("运行监测大屏完整渲染截图")

        with allure.step("Step 3: 点击未处置报警按钮"):
            monitor_page.click_unhandled_alarm()

        with allure.step("Step 4: 报警列表弹窗渲染截图"):
            monitor_page.take_allure_screenshot("报警列表弹窗渲染成功")

        with allure.step("Step 5: 点击报警列表中第一条记录的『定位』按钮"):
            monitor_page.click_locate_in_list()

        with allure.step("Step 6: 断言报警列表弹窗已被隐藏"):
            assert monitor_page.is_popup_hidden(timeout=5000), \
                "点击定位后报警列表弹窗未成功隐藏"

        with allure.step("Step 7: 等待地图 FlyTo 动画完成"):
            # WebGL 地图相机动画，保留必要等待
            monitor_page.page.wait_for_timeout(1500)

        with allure.step("Step 8: 运行监测-点击定位后地图视点飞入并居中截图"):
            monitor_page.take_allure_screenshot("运行监测-点击定位后地图视点飞入并居中")

        with allure.step("Step 9: 矩阵式扫射点击地图中心打点"):
            monitor_page.click_map_marker()

        with allure.step("Step 10: 报警信息弹窗截图"):
            monitor_page.take_allure_screenshot("运行监测-报警信息弹窗渲染成功")

        with allure.step("Step 11: 在报警信息弹窗中点击『查看详情』按钮"):
            monitor_page.click_view_details()

        with allure.step("Step 12: 断言详情页标题为『报警详情』"):
            detail_title = monitor_page.get_detail_title()
            assert detail_title == "报警详情", \
                f"详情页标题断言失败，期望: '报警详情'，实际: '{detail_title}'"

        with allure.step("Step 13: 报警详情页截图"):
            monitor_page.take_allure_screenshot("报警详情页截图")

        # ============ 第二部分：未处置预警流程 ============

        with allure.step("Step 14: 点击返回按钮，回到运行监测主大屏"):
            monitor_page.click_back_button()

        with allure.step("Step 15: 等待页面切换回运行监测主大屏"):
            # 等待页面稳定，确保已回到主大屏
            monitor_page.page.wait_for_timeout(1500)
            monitor_page.wait_for_dashboard_ready(timeout=30000)
            monitor_page.take_allure_screenshot("返回运行监测主大屏截图")

        with allure.step("Step 16: 点击未处置预警按钮"):
            monitor_page.click_unhandled_early_warning()

        with allure.step("Step 17: 预警列表弹窗渲染截图"):
            monitor_page.take_allure_screenshot("预警列表弹窗渲染成功")

        with allure.step("Step 18: 点击预警列表中第一条记录的『定位』按钮"):
            # 使用 no_wait_after=True 防止 3D 视角移动导致的 TimeoutError
            monitor_page.click_early_warning_locate(no_wait_after=True)

        with allure.step("Step 19: 断言预警列表弹窗已被隐藏"):
            assert monitor_page.is_popup_hidden(timeout=5000), \
                "点击定位后预警列表弹窗未成功隐藏"

        with allure.step("Step 20: 等待地图 FlyTo 动画完成"):
            # WebGL 地图相机动画，保留必要等待
            monitor_page.page.wait_for_timeout(1500)

        with allure.step("Step 21: 预警定位后地图视点飞入并居中截图"):
            monitor_page.take_allure_screenshot("运行监测-预警定位后地图视点飞入并居中")

        with allure.step("Step 22: 矩阵式扫射点击预警地图打点"):
            monitor_page.click_early_warning_map_marker()

        with allure.step("Step 23: 断言预警信息弹窗标题为『预警信息』"):
            popup_title = monitor_page.get_early_warning_popup_title()
            assert popup_title == "预警信息", \
                f"预警信息弹窗标题断言失败，期望: '预警信息'，实际: '{popup_title}'"

        with allure.step("Step 24: 预警信息弹窗截图"):
            monitor_page.take_allure_screenshot("运行监测-预警信息弹窗渲染成功")

        with allure.step("Step 25: 在预警信息弹窗中点击『查看详情』按钮"):
            monitor_page.click_early_warning_view_details()

        with allure.step("Step 26: 等待预警详情页加载"):
            monitor_page.page.wait_for_timeout(1000)

        with allure.step("Step 27: 测试完成-最终截图"):
            monitor_page.take_allure_screenshot("运行监测-测试完成最终状态")
