import pytest
from django.urls import reverse

from apps.reports.models import GeneratedReport
from apps.reports.services import generate_csv_bytes


@pytest.mark.django_db
class TestReportServices:
    def test_generate_csv(self, scenario):
        csv_bytes = generate_csv_bytes(scenario)
        assert isinstance(csv_bytes, bytes)
        content = csv_bytes.decode("utf-8")
        assert "Month" in content
        assert "Cumulative Savings" in content
        lines = content.strip().split("\n")
        assert len(lines) == 37  # header + 36 months


@pytest.mark.django_db
class TestReportViews:
    def test_report_list_requires_auth(self, client):
        resp = client.get(reverse("reports:report_list"))
        assert resp.status_code == 302

    def test_report_list(self, auth_client):
        resp = auth_client.get(reverse("reports:report_list"))
        assert resp.status_code == 200

    def test_download_csv(self, auth_client, scenario):
        resp = auth_client.get(
            reverse("reports:download_csv", kwargs={"scenario_pk": scenario.pk})
        )
        assert resp.status_code == 200
        assert resp["Content-Type"] == "text/csv"
        assert "attachment" in resp["Content-Disposition"]
        assert GeneratedReport.objects.filter(format="csv").exists()

    def test_download_csv_wrong_user(self, client, scenario):
        """Users cannot download reports for other users' scenarios."""
        from apps.accounts.models import User

        other = User.objects.create_user(
            username="other", email="other@example.com", password="pass123!"
        )
        client.login(username="other", password="pass123!")
        resp = client.get(
            reverse("reports:download_csv", kwargs={"scenario_pk": scenario.pk})
        )
        assert resp.status_code == 404


@pytest.mark.django_db
class TestGeneratedReportModel:
    def test_str(self, scenario, user):
        report = GeneratedReport.objects.create(
            owner=user,
            scenario=scenario,
            format=GeneratedReport.Format.PDF,
        )
        assert "PDF" in str(report)
        assert scenario.process_name in str(report) or scenario.name in str(report)
