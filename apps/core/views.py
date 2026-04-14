from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum
from django.urls import reverse
from django.views.generic import TemplateView

from apps.calculator.models import AutomationProject, Scenario


class HomeView(TemplateView):
    template_name = "core/home.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            from django.shortcuts import redirect

            return redirect("core:dashboard")
        return super().dispatch(request, *args, **kwargs)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "core/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        user = self.request.user
        projects = AutomationProject.objects.filter(owner=user)
        scenarios = Scenario.objects.filter(project__owner=user)

        ctx["total_projects"] = projects.count()
        ctx["total_scenarios"] = scenarios.count()
        ctx["recent_projects"] = projects.order_by("-created_at")[:5]

        totals = scenarios.aggregate(
            total_annual_savings=Sum("annual_cost_savings"),
            total_monthly_savings=Sum("monthly_cost_savings"),
        )
        ctx["total_annual_savings"] = totals["total_annual_savings"] or 0
        ctx["total_monthly_savings"] = totals["total_monthly_savings"] or 0
        return ctx


# ---------------------------------------------------------------------------
# Help / Documentation (Free: 4 pages only)
# ---------------------------------------------------------------------------

HELP_PAGES = [
    {"slug": "help_index", "title": "Help Center", "icon": "home", "public": True},
    {"slug": "help_getting_started", "title": "Getting Started", "icon": "play", "public": True},
    {"slug": "help_roi_metrics", "title": "Understanding ROI Metrics", "icon": "chart-bar", "public": False},
    {"slug": "help_glossary", "title": "Glossary & FAQ", "icon": "book-open", "public": True},
]


class HelpMixin:
    """Supplies sidebar navigation context to all help pages."""

    current_help_page = None

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        pages = []
        for p in HELP_PAGES:
            pages.append({**p, "url": reverse(f"core:{p['slug']}")})
        ctx["help_pages"] = pages
        ctx["current_help_page"] = self.current_help_page

        slugs = [p["slug"] for p in HELP_PAGES]
        try:
            idx = slugs.index(self.current_help_page)
        except ValueError:
            idx = 0
        ctx["prev_page"] = pages[idx - 1] if idx > 0 else None
        ctx["next_page"] = pages[idx + 1] if idx < len(pages) - 1 else None
        return ctx


class HelpIndexView(HelpMixin, TemplateView):
    template_name = "help/index.html"
    current_help_page = "help_index"


class HelpGettingStartedView(HelpMixin, TemplateView):
    template_name = "help/getting_started.html"
    current_help_page = "help_getting_started"


class HelpROIMetricsView(LoginRequiredMixin, HelpMixin, TemplateView):
    template_name = "help/roi_metrics.html"
    current_help_page = "help_roi_metrics"


class HelpGlossaryView(HelpMixin, TemplateView):
    template_name = "help/glossary.html"
    current_help_page = "help_glossary"
