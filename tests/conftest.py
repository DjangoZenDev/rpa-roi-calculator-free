import pytest

from apps.accounts.models import User
from apps.calculator.models import AutomationProject, Scenario


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="testuser",
        email="test@example.com",
        password="testpass123!",
    )


@pytest.fixture
def auth_client(client, user):
    client.login(username="testuser", password="testpass123!")
    return client


@pytest.fixture
def project(user):
    return AutomationProject.objects.create(
        owner=user,
        name="Invoice Automation",
        description="Automating invoice processing",
        department="Finance",
    )


@pytest.fixture
def scenario(project):
    return Scenario.objects.create(
        project=project,
        name="Baseline",
        process_name="Invoice Data Entry",
        manual_time_per_transaction=15,
        transactions_per_month=500,
        employee_hourly_rate=35,
        automation_development_cost=25000,
        monthly_maintenance_cost=500,
        error_rate_reduction=80,
        time_saved_per_transaction=85,
    )
