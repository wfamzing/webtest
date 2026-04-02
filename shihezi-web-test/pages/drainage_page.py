"""排水专项驾驶舱页面对象，继承通用驾驶舱基类。"""

from __future__ import annotations

from pages.dashboard_page import DashboardPage


class DrainagePage(DashboardPage):
    """排水专项驾驶舱页面对象。"""

    # 排水驾驶舱直达 URL
    DIRECT_URL = "http://47.104.166.91:38080/dashboard/drainage/index"

    # 页面特征文本
    PAGE_TITLE_TEXT = "石河子城市生命线排水决策支持"

    # 监测设备详情页 Tab 列表
    MONITORING_EQUIPMENT_TABS = [
        "实时监测",
        "关联设备",
        "报警记录",
        "更新日志",
    ]

    # 矩阵扫射点击偏移量（用于 3D 地图打点）
    GRID_CLICK_OFFSETS = [
        (0, 0),       # 中心点
        (0, -20),     # 北
        (0, -40),     # 远北
        (0, 20),      # 南
        (-20, -20),   # 西北
        (20, -20),    # 东北
    ]

    def enter_drainage_dashboard(self, timeout: int = 120000) -> None:
        """
        进入排水专项驾驶舱。

        Args:
            timeout: 导航超时时间（毫秒）
        """
        self.enter_dashboard(timeout)
