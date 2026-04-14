"""Report generation services: CSV only (Free version)."""

from __future__ import annotations

import csv
import io
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.calculator.models import Scenario


def generate_csv_bytes(scenario: Scenario) -> bytes:
    """Return CSV bytes for a scenario projection."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Month", "Cumulative Savings (\u20ac)", "Cumulative Cost (\u20ac)", "Net Benefit (\u20ac)"])
    for row in scenario.get_projection(36):
        writer.writerow([
            row["month"],
            row["cumulative_savings"],
            row["cumulative_cost"],
            row["net_benefit"],
        ])
    return buf.getvalue().encode("utf-8")
