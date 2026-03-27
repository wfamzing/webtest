"""应急调度大屏测试用例。"""

import allure
import pytest
from playwright.sync_api import Page
from pages.emergency_page import EmergencyPage


@allure.epic('石河子驾驶舱项目')
@allure.feature('综合专项驾驶舱')
@allure.story('应急调度')
class TestEmergencyDispatch:
    """应急调度大屏测试类。"""

    @pytest.mark.smoke
    @pytest.mark.e2e
    @allure.title("应急资源总览列表弹窗遍历测试")
    @allure.description("验证应急调度大屏中各资源模块的弹窗能够正常打开和关闭")
    def test_emergency_resource_popup_traversal(
        self,
        page: Page,
        emergency_page: EmergencyPage
    ) -> None:
        """
        应急资源总览列表弹窗遍历测试。

        测试步骤:
        1. 直飞应急调度大屏
        2. 遍历所有资源模块
        3. 验证每个资源弹窗能够正常打开、标题正确、关闭成功
        """
        # 应急资源列表
        resource_list = EmergencyPage.RESOURCE_LIST

        with allure.step("Step 1: 直飞应急调度大屏"):
            emergency_page.Maps()
            emergency_page.take_allure_screenshot("应急调度大屏初始加载")

        with allure.step("Step 2: 验证应急调度大屏页面加载成功"):
            # 等待页面稳定
            emergency_page.wait_for_page_ready(timeout=30000)

        # 遍历所有资源模块
        for idx, resource_name in enumerate(resource_list, start=1):
            with allure.step(f"Step {2 + idx * 3 - 1}: 点击'{resource_name}'资源项"):
                emergency_page.click_resource_item(resource_name)
                emergency_page.take_allure_screenshot(f"点击'{resource_name}'后弹窗状态")

            with allure.step(f"Step {2 + idx * 3}: 获取并验证'{resource_name}'弹窗标题"):
                title = emergency_page.get_popup_title()
                # 断言标题包含资源名称（可能是"应急预案列表"或"应急预案"等格式）
                assert resource_name in title, \
                    f"弹窗标题'{title}'不包含预期文本'{resource_name}'"
                allure.attach(
                    f"弹窗标题: {title}",
                    name=f"弹窗标题验证-{resource_name}",
                    attachment_type=allure.attachment_type.TEXT
                )

            with allure.step(f"Step {2 + idx * 3 + 1}: 关闭'{resource_name}'弹窗"):
                emergency_page.close_popup()
                # 验证弹窗已关闭
                assert emergency_page.is_popup_hidden(timeout=5000), \
                    f"'{resource_name}'弹窗未成功关闭"
                emergency_page.take_allure_screenshot(f"'{resource_name}'弹窗关闭后状态")

        # 最终截图
        with allure.step(f"Step {3 + len(resource_list) * 3}: 所有资源弹窗遍历完成"):
            emergency_page.take_allure_screenshot("所有资源弹窗遍历完成")
