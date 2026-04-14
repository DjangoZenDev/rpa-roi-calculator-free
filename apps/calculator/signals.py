import logging

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Scenario

logger = logging.getLogger(__name__)


@receiver(post_save, sender=Scenario)
def log_scenario_saved(sender, instance, created, **kwargs):
    action = "created" if created else "updated"
    logger.info(
        "Scenario %s %s: ROI=%.2f%%, Payback=%.1f months",
        instance.name,
        action,
        instance.annual_roi,
        instance.payback_period_months,
    )
