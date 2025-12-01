from django import template

register = template.Library()

def format_rupiah(value):
    """
    Format a number as Indonesian Rupiah currency with thousand separators.
    Example: 50000 becomes "50.000"
    """
    try:
        value = int(float(value))
        return "{:,}".format(value).replace(',', '.')
    except (ValueError, TypeError):
        return value

@register.filter
def rupiah_currency(value):
    """
    Template filter to format a number as Indonesian Rupiah currency.
    Usage in template: {{ price|rupiah_currency }}
    """
    return format_rupiah(value)

@register.filter
def format_number_thousands(value):
    """
    Format a number with thousand separators using dot.
    Example: 50000 becomes "50.000"
    """
    return format_rupiah(value)

@register.filter
def get_item(dictionary, key):
    """
    Get a dictionary item by key from a template.
    Usage: {{ my_dict|get_item:key_value }}
    """
    if dictionary is None:
        return None
    return dictionary.get(key, None)

