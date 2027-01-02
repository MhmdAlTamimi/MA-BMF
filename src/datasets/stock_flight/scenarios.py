"""Flight, Stock and Stock without Nasdaq claims."""
from .data import join, load, read_stock, read_value


def stock_without_nasdaq():
    """Remove the site before equal values are joined, so that its values cannot become labels."""
    labels, days = {}, []
    for _, _, reports in read_stock():
        day = {}
        for site, stock, p, text in reports:
            value = read_value(text, p)
            if site != "nasdaq-com" and value is not None:
                day.setdefault((stock, p), {})[site] = join(value, labels.setdefault((stock, p), []), p)
        days.append(day)
    return days


def datasets():
    """Yield each name with its daily reports and its daily true values."""
    yield "Flight", *load("flight")
    days, truths = load("stock")
    yield "Stock", days, truths
    yield "Stock without Nasdaq", stock_without_nasdaq(), truths
