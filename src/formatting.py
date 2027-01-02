"""Markdown tables for experiment summaries."""
def table(title, header, rows):
    print(f"\n{title}\n\n| {' | '.join(header)} |\n|---|{'---:|' * (len(header) - 1)}")
    for row in rows:
        print("|", " | ".join(map(show_number, row)), "|")


def show_number(cell):
    return f"{cell:,}" if isinstance(cell, int) else cell
