from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class AutomationProject(TimeStampedModel):
    """An RPA automation project that contains multiple scenarios."""

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="projects",
    )
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    department = models.CharField(max_length=255, blank=True)
    company_name = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["owner", "-created_at"]),
        ]

    def __str__(self):
        return self.name

    @property
    def scenario_count(self):
        return self.scenarios.count()

    @property
    def best_roi(self):
        best = self.scenarios.order_by("-annual_roi").first()
        return best.annual_roi if best else 0


class Scenario(TimeStampedModel):
    """A single ROI calculation scenario within a project."""

    project = models.ForeignKey(
        AutomationProject,
        on_delete=models.CASCADE,
        related_name="scenarios",
    )
    name = models.CharField(max_length=255, default="Default Scenario")

    # --- Inputs ---
    process_name = models.CharField(max_length=255)
    manual_time_per_transaction = models.DecimalField(
        max_digits=10, decimal_places=2,
        help_text="Current manual time per transaction (minutes)",
    )
    transactions_per_month = models.PositiveIntegerField(
        help_text="Number of transactions processed per month",
    )
    employee_hourly_rate = models.DecimalField(
        max_digits=10, decimal_places=2,
        help_text="Average employee hourly rate",
    )
    automation_development_cost = models.DecimalField(
        max_digits=12, decimal_places=2,
        help_text="One-time automation development cost",
    )
    monthly_maintenance_cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=0,
        help_text="Monthly maintenance/license cost",
    )
    error_rate_reduction = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        help_text="Expected error rate reduction (%)",
    )
    time_saved_per_transaction = models.DecimalField(
        max_digits=5, decimal_places=2,
        help_text="Time saved per transaction after automation (%)",
    )

    # --- Computed results (cached) ---
    monthly_time_saved_hours = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, editable=False,
    )
    monthly_cost_savings = models.DecimalField(
        max_digits=12, decimal_places=2, default=0, editable=False,
    )
    annual_cost_savings = models.DecimalField(
        max_digits=14, decimal_places=2, default=0, editable=False,
    )
    annual_roi = models.DecimalField(
        max_digits=10, decimal_places=2, default=0, editable=False,
    )
    payback_period_months = models.DecimalField(
        max_digits=8, decimal_places=2, default=0, editable=False,
    )
    break_even_month = models.PositiveIntegerField(default=0, editable=False)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["project", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.name} - {self.process_name}"

    def save(self, *args, **kwargs):
        self._calculate()
        super().save(*args, **kwargs)

    def _calculate(self):
        """Compute all ROI metrics from inputs."""
        from .services import ROICalculator

        result = ROICalculator.calculate(
            manual_time_per_transaction=float(self.manual_time_per_transaction),
            transactions_per_month=self.transactions_per_month,
            employee_hourly_rate=float(self.employee_hourly_rate),
            automation_development_cost=float(self.automation_development_cost),
            monthly_maintenance_cost=float(self.monthly_maintenance_cost),
            error_rate_reduction=float(self.error_rate_reduction),
            time_saved_per_transaction=float(self.time_saved_per_transaction),
        )
        self.monthly_time_saved_hours = result["monthly_time_saved_hours"]
        self.monthly_cost_savings = result["monthly_cost_savings"]
        self.annual_cost_savings = result["annual_cost_savings"]
        self.annual_roi = result["annual_roi"]
        self.payback_period_months = result["payback_period_months"]
        self.break_even_month = result["break_even_month"]

    def get_projection(self, months=36):
        """Return month-by-month cumulative savings projection."""
        from .services import ROICalculator

        return ROICalculator.get_projection(
            monthly_savings=float(self.monthly_cost_savings),
            monthly_maintenance=float(self.monthly_maintenance_cost),
            development_cost=float(self.automation_development_cost),
            months=months,
        )
