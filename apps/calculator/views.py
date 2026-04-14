import json

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from .forms import ProjectForm, ScenarioForm
from .models import AutomationProject, Scenario
from .services import ROICalculator

# Free version limits
MAX_PROJECTS = 1
MAX_SCENARIOS_PER_PROJECT = 2


class OwnerMixin(LoginRequiredMixin):
    """Ensure the user only accesses their own projects."""

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)


# ---------------------------------------------------------------------------
# Project views
# ---------------------------------------------------------------------------
class ProjectListView(OwnerMixin, ListView):
    model = AutomationProject
    template_name = "calculator/project_list.html"
    context_object_name = "projects"
    paginate_by = 12

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["can_create_project"] = AutomationProject.objects.filter(
            owner=self.request.user
        ).count() < MAX_PROJECTS
        ctx["max_projects"] = MAX_PROJECTS
        return ctx


class ProjectCreateView(LoginRequiredMixin, CreateView):
    model = AutomationProject
    form_class = ProjectForm
    template_name = "calculator/project_form.html"

    def dispatch(self, request, *args, **kwargs):
        if AutomationProject.objects.filter(owner=request.user).count() >= MAX_PROJECTS:
            messages.warning(
                request,
                f"Free version is limited to {MAX_PROJECTS} project. Upgrade to Premium for unlimited projects.",
            )
            return redirect("calculator:project_list")
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, "Project created successfully.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("calculator:project_detail", kwargs={"pk": self.object.pk})


class ProjectDetailView(OwnerMixin, DetailView):
    model = AutomationProject
    template_name = "calculator/project_detail.html"
    context_object_name = "project"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["scenarios"] = self.object.scenarios.all()
        ctx["scenario_form"] = ScenarioForm()
        ctx["can_create_scenario"] = self.object.scenarios.count() < MAX_SCENARIOS_PER_PROJECT
        ctx["max_scenarios"] = MAX_SCENARIOS_PER_PROJECT
        return ctx


class ProjectUpdateView(OwnerMixin, UpdateView):
    model = AutomationProject
    form_class = ProjectForm
    template_name = "calculator/project_form.html"

    def form_valid(self, form):
        messages.success(self.request, "Project updated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("calculator:project_detail", kwargs={"pk": self.object.pk})


class ProjectDeleteView(OwnerMixin, DeleteView):
    model = AutomationProject
    success_url = reverse_lazy("calculator:project_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Project deleted.")
        return super().delete(request, *args, **kwargs)


# ---------------------------------------------------------------------------
# Scenario views
# ---------------------------------------------------------------------------
class ScenarioCreateView(LoginRequiredMixin, CreateView):
    model = Scenario
    form_class = ScenarioForm
    template_name = "calculator/scenario_form.html"

    def dispatch(self, request, *args, **kwargs):
        self.project = get_object_or_404(
            AutomationProject, pk=kwargs["project_pk"], owner=request.user
        )
        if self.project.scenarios.count() >= MAX_SCENARIOS_PER_PROJECT:
            messages.warning(
                request,
                f"Free version is limited to {MAX_SCENARIOS_PER_PROJECT} scenarios per project. Upgrade to Premium for unlimited scenarios.",
            )
            return redirect(
                reverse("calculator:project_detail", kwargs={"pk": self.project.pk})
            )
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["project"] = self.project
        return ctx

    def form_valid(self, form):
        form.instance.project = self.project
        messages.success(self.request, "Scenario saved and ROI calculated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("calculator:scenario_detail", kwargs={"pk": self.object.pk})


class ScenarioDetailView(LoginRequiredMixin, DetailView):
    model = Scenario
    template_name = "calculator/scenario_detail.html"
    context_object_name = "scenario"

    def get_queryset(self):
        return Scenario.objects.filter(project__owner=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["projection"] = self.object.get_projection(36)
        ctx["projection_json"] = json.dumps(self.object.get_projection(36))
        return ctx


class ScenarioUpdateView(LoginRequiredMixin, UpdateView):
    model = Scenario
    form_class = ScenarioForm
    template_name = "calculator/scenario_form.html"

    def get_queryset(self):
        return Scenario.objects.filter(project__owner=self.request.user)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["project"] = self.object.project
        return ctx

    def form_valid(self, form):
        messages.success(self.request, "Scenario updated.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("calculator:scenario_detail", kwargs={"pk": self.object.pk})


class ScenarioDeleteView(LoginRequiredMixin, DeleteView):
    model = Scenario

    def get_queryset(self):
        return Scenario.objects.filter(project__owner=self.request.user)

    def get_success_url(self):
        return reverse(
            "calculator:project_detail",
            kwargs={"pk": self.object.project.pk},
        )

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Scenario deleted.")
        return super().delete(request, *args, **kwargs)


# ---------------------------------------------------------------------------
# Live calculation (HTMX endpoint)
# ---------------------------------------------------------------------------
class LiveCalculateView(LoginRequiredMixin, View):
    """HTMX endpoint: receives form data, returns calculated results as JSON."""

    def post(self, request, *args, **kwargs):
        try:
            data = {
                "manual_time_per_transaction": float(request.POST.get("manual_time_per_transaction", 0)),
                "transactions_per_month": int(request.POST.get("transactions_per_month", 0)),
                "employee_hourly_rate": float(request.POST.get("employee_hourly_rate", 0)),
                "automation_development_cost": float(request.POST.get("automation_development_cost", 0)),
                "monthly_maintenance_cost": float(request.POST.get("monthly_maintenance_cost", 0)),
                "error_rate_reduction": float(request.POST.get("error_rate_reduction", 0)),
                "time_saved_per_transaction": float(request.POST.get("time_saved_per_transaction", 0)),
            }
            result = ROICalculator.calculate(**data)
            return JsonResponse(result)
        except (ValueError, TypeError, ZeroDivisionError):
            return JsonResponse({"error": "Invalid input"}, status=400)
