from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.views import View

from apps.calculator.models import Scenario

from .services import generate_csv_bytes


class DownloadCSVView(LoginRequiredMixin, View):
    def get(self, request, scenario_pk):
        scenario = get_object_or_404(
            Scenario, pk=scenario_pk, project__owner=request.user
        )
        csv_bytes = generate_csv_bytes(scenario)

        filename = f"roi_report_{scenario.process_name[:30].replace(' ', '_')}.csv"
        response = HttpResponse(csv_bytes, content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response
