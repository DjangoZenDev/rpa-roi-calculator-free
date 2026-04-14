from django import forms

from .models import AutomationProject, Scenario

tw = "w-full rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-700 px-4 py-2.5 text-gray-900 dark:text-white focus:ring-2 focus:ring-blue-500 focus:border-blue-500"


class ProjectForm(forms.ModelForm):
    class Meta:
        model = AutomationProject
        fields = ("name", "description", "department", "company_name")
        widgets = {
            "name": forms.TextInput(attrs={"class": tw, "placeholder": "e.g. Invoice Processing Automation"}),
            "description": forms.Textarea(attrs={"class": tw, "rows": 3, "placeholder": "Brief project description..."}),
            "department": forms.TextInput(attrs={"class": tw, "placeholder": "e.g. Finance"}),
            "company_name": forms.TextInput(attrs={"class": tw, "placeholder": "Your company name"}),
        }


class ScenarioForm(forms.ModelForm):
    class Meta:
        model = Scenario
        fields = (
            "name",
            "process_name",
            "manual_time_per_transaction",
            "transactions_per_month",
            "employee_hourly_rate",
            "automation_development_cost",
            "monthly_maintenance_cost",
            "error_rate_reduction",
            "time_saved_per_transaction",
        )
        widgets = {
            "name": forms.TextInput(attrs={"class": tw, "placeholder": "Scenario name"}),
            "process_name": forms.TextInput(attrs={"class": tw, "placeholder": "e.g. Invoice Data Entry"}),
            "manual_time_per_transaction": forms.NumberInput(attrs={"class": tw, "step": "0.01", "min": "0", "placeholder": "15", "x-model": "manual_time"}),
            "transactions_per_month": forms.NumberInput(attrs={"class": tw, "min": "0", "placeholder": "500", "x-model": "transactions"}),
            "employee_hourly_rate": forms.NumberInput(attrs={"class": tw, "step": "0.01", "min": "0", "placeholder": "35.00", "x-model": "hourly_rate"}),
            "automation_development_cost": forms.NumberInput(attrs={"class": tw, "step": "0.01", "min": "0", "placeholder": "25000", "x-model": "dev_cost"}),
            "monthly_maintenance_cost": forms.NumberInput(attrs={"class": tw, "step": "0.01", "min": "0", "placeholder": "500", "x-model": "maintenance"}),
            "error_rate_reduction": forms.NumberInput(attrs={"class": tw, "step": "0.01", "min": "0", "max": "100", "placeholder": "80", "x-model": "error_reduction"}),
            "time_saved_per_transaction": forms.NumberInput(attrs={"class": tw, "step": "0.01", "min": "0", "max": "100", "placeholder": "85", "x-model": "time_saved"}),
        }
