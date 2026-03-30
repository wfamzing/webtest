"""页面对象包。"""

from pages.base_page import BasePage
from pages.login_page import LoginPage
from pages.workbench_page import WorkbenchPage
from pages.cockpit_page import CockpitPage
from pages.risk_dashboard_page import RiskDashboardPage
from pages.monitor_page import MonitorPage
from pages.emergency_page import EmergencyPage
from pages.gas_page import GasPage

__all__ = [
    "BasePage",
    "LoginPage",
    "WorkbenchPage",
    "CockpitPage",
    "RiskDashboardPage",
    "MonitorPage",
    "EmergencyPage",
    "GasPage",
]
