#!/usr/bin/env python3
"""Clock for waybar whose tooltip is a three month calendar: last month, this
month and next month side by side.  Waybar's own clock can only show one month
or the whole year.

Runs for as long as waybar does and prints one JSON line each time the minute
changes.  It polls once a second rather than sleeping to the next minute so the
clock is right straight after a resume from suspend.
"""
import calendar
import datetime
import json
import time

CLOCK_FORMAT = "%m-%d   %H:%M"

# Jellybeans
MONTH = "#8197bf"
WEEKDAY = "#8fbfdc"
DAY = "#e8e8d3"
OTHER_DAY = "#888888"  # days in the months either side
TODAY_FG = "#151515"
TODAY_BG = "#fad07a"

WIDTH = 20  # seven two-character days and the spaces between them
GAP = "   "

cal = calendar.Calendar(firstweekday=calendar.SUNDAY)


def span(text, color, extra=""):
    return f"<span color='{color}'{extra}>{text}</span>"


def month_lines(year, month, today):
    """The eight lines of one month, each WIDTH characters wide once the
    markup is stripped."""
    current = (year, month) == (today.year, today.month)
    title = f"{calendar.month_name[month]} {year}".center(WIDTH)
    names = " ".join(calendar.day_abbr[d][:2] for d in cal.iterweekdays())
    lines = [span(f"<b>{title}</b>", MONTH), span(names, WEEKDAY)]

    weeks = cal.monthdayscalendar(year, month)
    weeks += [[0] * 7] * (6 - len(weeks))  # every month the same height
    for week in weeks:
        cells = []
        for day in week:
            if day == 0:
                cells.append("  ")
            elif current and day == today.day:
                cells.append(span(f"<b>{day:2}</b>", TODAY_FG,
                                  f" background='{TODAY_BG}'"))
            else:
                cells.append(span(f"{day:2}", DAY if current else OTHER_DAY))
        lines.append(" ".join(cells))
    return lines


def tooltip(today):
    months = []
    for offset in (-1, 0, 1):
        year, month = divmod(today.year * 12 + today.month - 1 + offset, 12)
        months.append(month_lines(year, month + 1, today))
    rows = (GAP.join(row) for row in zip(*months))
    # GTK wraps tooltips at about 50 characters of the interface font, which
    # three months of full size monospace overruns.  Small type fits.
    return "<tt><small>" + "\n".join(rows) + "</small></tt>"


def main():
    last = None
    while True:
        now = datetime.datetime.now()
        text = now.strftime(CLOCK_FORMAT)
        if text != last:
            print(json.dumps({"text": text, "tooltip": tooltip(now.date())}),
                  flush=True)
            last = text
        time.sleep(1)


if __name__ == "__main__":
    main()
