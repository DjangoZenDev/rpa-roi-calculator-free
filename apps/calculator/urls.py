from django.urls import path

from . import views

app_name = "calculator"

urlpatterns = [
    # Projects
    path("", views.ProjectListView.as_view(), name="project_list"),
    path("new/", views.ProjectCreateView.as_view(), name="project_create"),
    path("<uuid:pk>/", views.ProjectDetailView.as_view(), name="project_detail"),
    path("<uuid:pk>/edit/", views.ProjectUpdateView.as_view(), name="project_update"),
    path("<uuid:pk>/delete/", views.ProjectDeleteView.as_view(), name="project_delete"),
    # Scenarios
    path(
        "<uuid:project_pk>/scenarios/new/",
        views.ScenarioCreateView.as_view(),
        name="scenario_create",
    ),
    path(
        "scenarios/<uuid:pk>/",
        views.ScenarioDetailView.as_view(),
        name="scenario_detail",
    ),
    path(
        "scenarios/<uuid:pk>/edit/",
        views.ScenarioUpdateView.as_view(),
        name="scenario_update",
    ),
    path(
        "scenarios/<uuid:pk>/delete/",
        views.ScenarioDeleteView.as_view(),
        name="scenario_delete",
    ),
    # Live calculation (HTMX)
    path("calculate/", views.LiveCalculateView.as_view(), name="live_calculate"),
]
