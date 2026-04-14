from django.urls import path

from . import views

app_name = "reports"

urlpatterns = [
    path("csv/<uuid:scenario_pk>/", views.DownloadCSVView.as_view(), name="download_csv"),
]
