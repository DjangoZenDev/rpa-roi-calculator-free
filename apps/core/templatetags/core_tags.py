from django import template

register = template.Library()


@register.filter
def currency(value, symbol=None):
    """Format a number as currency."""
    try:
        val = float(value)
        sym = symbol if symbol else "\u20ac"
        return f"{sym}{val:,.2f}"
    except (ValueError, TypeError):
        return f"{symbol or chr(8364)}0.00"


@register.filter
def percentage(value):
    """Format a number as a percentage."""
    try:
        val = float(value)
        return f"{val:.1f}%"
    except (ValueError, TypeError):
        return "0.0%"


@register.filter
def hours(value):
    """Format a number as hours."""
    try:
        val = float(value)
        return f"{val:,.1f} hrs"
    except (ValueError, TypeError):
        return "0.0 hrs"
