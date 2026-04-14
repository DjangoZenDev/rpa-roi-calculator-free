from django.contrib import admin

from .models import AutomationProject, Scenario


class ScenarioInline(admin.TabularInline):
    model = Scenario
    extra = 0
    readonly_fields = (
        "monthly_time_saved_hours",
        "monthly_cost_savings",
        "annual_cost_savings",
        "annual_roi",
        "payback_period_months",
        "break_even_month",
    )


@admin.register(AutomationProject)
class AutomationProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "department", "scenario_count", "created_at")
    list_filter = ("created_at", "department")
    search_fields = ("name", "owner__email", "department")
    inlines = [ScenarioInline]
    readonly_fields = ("id", "created_at", "updated_at")

    def scenario_count(self, obj):
        return obj.scenarios.count()

    scenario_count.short_description = "Scenarios"


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "process_name",
        "project",
        "monthly_cost_savings",
        "annual_roi",
        "payback_period_months",
        "created_at",
    )
    list_filter = ("created_at",)
    search_fields = ("name", "process_name", "project__name")
    readonly_fields = (
        "id",
        "monthly_time_saved_hours",
        "monthly_cost_savings",
        "annual_cost_savings",
        "annual_roi",
        "payback_period_months",
        "break_even_month",
        "created_at",
        "updated_at",
    )
