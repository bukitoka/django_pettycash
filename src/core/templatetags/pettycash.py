from django import template

register = template.Library()


@register.filter
def rupiah(value) -> str:
    """1500000 -> "Rp. 1.500.000", keeping the sign."""
    if value is None or value == "":
        return "-"
    number = int(value)
    sign = "-" if number < 0 else ""
    return f"{sign}Rp. " + f"{abs(number):,}".replace(",", ".")


@register.simple_tag(takes_context=True)
def query_string_page(context, page) -> str:
    """Current query string with `page` replaced."""
    query = context["request"].GET.copy()
    query["page"] = page
    return query.urlencode()
