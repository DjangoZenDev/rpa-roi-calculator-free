import pytest
from django.urls import reverse

from apps.calculator.models import AutomationProject, Scenario
from apps.calculator.services import ROICalculator


class TestROICalculatorService:
    """Tests for the pure calculation logic — no DB needed."""

    def test_basic_calculation(self):
        result = ROICalculator.calculate(
            manual_time_per_transaction=15,
            transactions_per_month=500,
            employee_hourly_rate=35,
            automation_development_cost=25000,
            monthly_maintenance_cost=500,
            error_rate_reduction=80,
            time_saved_per_transaction=85,
        )
        assert result["monthly_time_saved_hours"] > 0
        assert result["monthly_cost_savings"] > 0
        assert result["annual_cost_savings"] > 0
        assert result["annual_roi"] > 0
        assert result["payback_period_months"] > 0
        assert result["break_even_month"] > 0

    def test_zero_development_cost(self):
        result = ROICalculator.calculate(
            manual_time_per_transaction=10,
            transactions_per_month=100,
            employee_hourly_rate=25,
            automation_development_cost=0,
            time_saved_per_transaction=50,
        )
        assert result["annual_roi"] == 9999.99
        assert result["payback_period_months"] == 0

    def test_no_time_saved(self):
        result = ROICalculator.calculate(
            manual_time_per_transaction=10,
            transactions_per_month=100,
            employee_hourly_rate=25,
            automation_development_cost=10000,
            time_saved_per_transaction=0,
        )
        assert result["monthly_time_saved_hours"] == 0
        assert result["monthly_cost_savings"] == 0

    def test_time_saved_hours_calculation(self):
        result = ROICalculator.calculate(
            manual_time_per_transaction=60,  # 60 minutes
            transactions_per_month=100,
            employee_hourly_rate=30,
            automation_development_cost=10000,
            time_saved_per_transaction=100,  # 100% saved
        )
        # 60 min * 100% * 100 txns = 6000 min = 100 hours
        assert result["monthly_time_saved_hours"] == 100.0

    def test_projection(self):
        projection = ROICalculator.get_projection(
            monthly_savings=5000,
            monthly_maintenance=500,
            development_cost=25000,
            months=12,
        )
        assert len(projection) == 12
        assert projection[0]["month"] == 1
        assert projection[0]["cumulative_savings"] == 5000
        assert projection[0]["cumulative_cost"] == 25500  # 25000 + 500
        assert projection[-1]["month"] == 12

    def test_projection_break_even(self):
        projection = ROICalculator.get_projection(
            monthly_savings=10000,
            monthly_maintenance=0,
            development_cost=25000,
            months=36,
        )
        # Month 3: savings=30000, cost=25000, net=5000 > 0
        assert projection[2]["net_benefit"] > 0
        # Month 2: savings=20000, cost=25000, net=-5000 < 0
        assert projection[1]["net_benefit"] < 0


@pytest.mark.django_db
class TestAutomationProjectModel:
    def test_create_project(self, user):
        project = AutomationProject.objects.create(
            owner=user, name="Test Project"
        )
        assert str(project) == "Test Project"
        assert project.scenario_count == 0
        assert project.best_roi == 0

    def test_project_ordering(self, user):
        p1 = AutomationProject.objects.create(owner=user, name="First")
        p2 = AutomationProject.objects.create(owner=user, name="Second")
        projects = list(AutomationProject.objects.filter(owner=user))
        assert projects[0] == p2  # newest first


@pytest.mark.django_db
class TestScenarioModel:
    def test_scenario_auto_calculates(self, project):
        scenario = Scenario.objects.create(
            project=project,
            name="Test",
            process_name="Test Process",
            manual_time_per_transaction=15,
            transactions_per_month=500,
            employee_hourly_rate=35,
            automation_development_cost=25000,
            monthly_maintenance_cost=500,
            error_rate_reduction=80,
            time_saved_per_transaction=85,
        )
        assert scenario.monthly_cost_savings > 0
        assert scenario.annual_roi > 0
        assert scenario.payback_period_months > 0

    def test_scenario_str(self, scenario):
        assert "Baseline" in str(scenario)
        assert "Invoice Data Entry" in str(scenario)

    def test_scenario_projection(self, scenario):
        projection = scenario.get_projection(12)
        assert len(projection) == 12


@pytest.mark.django_db
class TestProjectViews:
    def test_project_list_requires_auth(self, client):
        resp = client.get(reverse("calculator:project_list"))
        assert resp.status_code == 302

    def test_project_list(self, auth_client, project):
        resp = auth_client.get(reverse("calculator:project_list"))
        assert resp.status_code == 200
        assert b"Invoice Automation" in resp.content

    def test_project_create(self, auth_client):
        resp = auth_client.post(reverse("calculator:project_create"), {
            "name": "New Project",
            "description": "A test project",
            "department": "IT",
        })
        assert resp.status_code == 302
        assert AutomationProject.objects.filter(name="New Project").exists()

    def test_project_detail(self, auth_client, project):
        resp = auth_client.get(
            reverse("calculator:project_detail", kwargs={"pk": project.pk})
        )
        assert resp.status_code == 200

    def test_project_isolation(self, client, project):
        """Users cannot see other users' projects."""
        from apps.accounts.models import User

        other = User.objects.create_user(
            username="other", email="other@example.com", password="pass123!"
        )
        client.login(username="other", password="pass123!")
        resp = client.get(
            reverse("calculator:project_detail", kwargs={"pk": project.pk})
        )
        assert resp.status_code == 404


@pytest.mark.django_db
class TestScenarioViews:
    def test_scenario_create(self, auth_client, project):
        resp = auth_client.post(
            reverse("calculator:scenario_create", kwargs={"project_pk": project.pk}),
            {
                "name": "New Scenario",
                "process_name": "Test Process",
                "manual_time_per_transaction": 10,
                "transactions_per_month": 200,
                "employee_hourly_rate": 30,
                "automation_development_cost": 15000,
                "monthly_maintenance_cost": 300,
                "error_rate_reduction": 50,
                "time_saved_per_transaction": 70,
            },
        )
        assert resp.status_code == 302
        assert Scenario.objects.filter(name="New Scenario").exists()

    def test_scenario_detail(self, auth_client, scenario):
        resp = auth_client.get(
            reverse("calculator:scenario_detail", kwargs={"pk": scenario.pk})
        )
        assert resp.status_code == 200

    def test_live_calculate(self, auth_client):
        resp = auth_client.post(
            reverse("calculator:live_calculate"),
            {
                "manual_time_per_transaction": 15,
                "transactions_per_month": 500,
                "employee_hourly_rate": 35,
                "automation_development_cost": 25000,
                "monthly_maintenance_cost": 500,
                "error_rate_reduction": 80,
                "time_saved_per_transaction": 85,
            },
        )
        assert resp.status_code == 200
        data = resp.json()
        assert "monthly_cost_savings" in data
        assert "annual_roi" in data
        assert "projection" in data

    def test_compare_view(self, auth_client, project):
        s1 = Scenario.objects.create(
            project=project, name="S1", process_name="P1",
            manual_time_per_transaction=10, transactions_per_month=100,
            employee_hourly_rate=25, automation_development_cost=10000,
            time_saved_per_transaction=50,
        )
        s2 = Scenario.objects.create(
            project=project, name="S2", process_name="P2",
            manual_time_per_transaction=20, transactions_per_month=200,
            employee_hourly_rate=30, automation_development_cost=20000,
            time_saved_per_transaction=60,
        )
        resp = auth_client.get(
            reverse("calculator:compare") + f"?ids={s1.pk}&ids={s2.pk}"
        )
        assert resp.status_code == 200
