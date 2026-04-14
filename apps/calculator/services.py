"""Pure-logic ROI calculation service — no Django dependencies."""

from __future__ import annotations

import math


class ROICalculator:
    """Stateless calculator for RPA ROI metrics."""

    @staticmethod
    def calculate(
        *,
        manual_time_per_transaction: float,
        transactions_per_month: int,
        employee_hourly_rate: float,
        automation_development_cost: float,
        monthly_maintenance_cost: float = 0,
        error_rate_reduction: float = 0,
        time_saved_per_transaction: float = 0,
    ) -> dict:
        # Monthly time saved (hours)
        time_saved_pct = time_saved_per_transaction / 100.0
        minutes_saved_per_txn = manual_time_per_transaction * time_saved_pct
        total_minutes_saved = minutes_saved_per_txn * transactions_per_month
        monthly_time_saved_hours = total_minutes_saved / 60.0

        # Monthly cost savings (labor)
        monthly_labor_savings = monthly_time_saved_hours * employee_hourly_rate

        # Error-reduction bonus (modeled as % of labor savings)
        error_bonus = monthly_labor_savings * (error_rate_reduction / 100.0)
        monthly_gross_savings = monthly_labor_savings + error_bonus

        # Net monthly savings
        monthly_cost_savings = monthly_gross_savings - monthly_maintenance_cost

        # Annual
        annual_cost_savings = monthly_cost_savings * 12

        # ROI %
        if automation_development_cost > 0:
            annual_roi = (
                (annual_cost_savings - automation_development_cost)
                / automation_development_cost
                * 100
            )
        else:
            annual_roi = 0 if annual_cost_savings <= 0 else 9999.99

        # Payback period (months)
        if monthly_cost_savings > 0:
            payback_period_months = automation_development_cost / monthly_cost_savings
        else:
            payback_period_months = 0

        # Break-even month
        break_even_month = math.ceil(payback_period_months) if monthly_cost_savings > 0 else 0

        return {
            "monthly_time_saved_hours": round(monthly_time_saved_hours, 2),
            "monthly_cost_savings": round(monthly_cost_savings, 2),
            "annual_cost_savings": round(annual_cost_savings, 2),
            "annual_roi": round(annual_roi, 2),
            "payback_period_months": round(payback_period_months, 2),
            "break_even_month": break_even_month,
        }

    @staticmethod
    def get_projection(
        *,
        monthly_savings: float,
        monthly_maintenance: float,
        development_cost: float,
        months: int = 36,
    ) -> list[dict]:
        """Return month-by-month cumulative savings vs. cost."""
        projection = []
        cumulative_savings = 0.0
        cumulative_cost = development_cost

        for month in range(1, months + 1):
            cumulative_savings += monthly_savings
            cumulative_cost += monthly_maintenance
            net = cumulative_savings - cumulative_cost
            projection.append(
                {
                    "month": month,
                    "cumulative_savings": round(cumulative_savings, 2),
                    "cumulative_cost": round(cumulative_cost, 2),
                    "net_benefit": round(net, 2),
                }
            )
        return projection
