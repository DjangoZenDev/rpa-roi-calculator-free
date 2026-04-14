from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    # Help / Documentation (Free: 4 pages)
    path("help/", views.HelpIndexView.as_view(), name="help_index"),
    path("help/getting-started/", views.HelpGettingStartedView.as_view(), name="help_getting_started"),
    path("help/roi-metrics/", views.HelpROIMetricsView.as_view(), name="help_roi_metrics"),
    path("help/glossary/", views.HelpGlossaryView.as_view(), name="help_glossary"),
]
