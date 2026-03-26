"""Reusable input / output helper functions (no database dependency)."""

from datetime import date, datetime


# ── text prompts ─────────────────────────────────────────────────────────────


def prompt_non_empty(message: str, default: str | None = None) -> str:
    while True:
        value = input(message).strip()
        if value:
            return value
        if default is not None:
            return default
        print("Value cannot be empty.")


def prompt_optional_text(
    message: str,
    default: str | None = None,
    allow_clear: bool = False,
) -> str | None:
    value = input(message).strip()
    if not value:
        return default
    if allow_clear and value == "0":
        return None
    return value


# ── numeric prompts ──────────────────────────────────────────────────────────


def prompt_int(
    message: str,
    minimum: int | None = None,
    default: int | None = None,
    allow_none: bool = False,
) -> int | None:
    while True:
        value = input(message).strip()
        if not value:
            if default is not None:
                return default
            if allow_none:
                return None
        try:
            number = int(value)
            if minimum is not None and number < minimum:
                print(f"Value must be at least {minimum}.")
                continue
            return number
        except ValueError:
            print("Enter a valid integer.")


def prompt_float(
    message: str,
    minimum: float | None = None,
    default: float | None = None,
) -> float:
    while True:
        value = input(message).strip()
        if not value and default is not None:
            return default
        try:
            number = float(value)
            if minimum is not None and number < minimum:
                print(f"Value must be at least {minimum}.")
                continue
            return number
        except ValueError:
            print("Enter a valid number.")


# ── date / time prompts ─────────────────────────────────────────────────────


def prompt_date(
    message: str,
    allow_blank: bool = False,
    default: str | None = None,
) -> str:
    while True:
        value = input(message).strip()
        if not value:
            if default is not None:
                return default
            if allow_blank:
                return str(date.today())
        try:
            return str(datetime.strptime(value, "%Y-%m-%d").date())
        except ValueError:
            print("Enter date in YYYY-MM-DD format.")


def prompt_time(message: str, default: str | None = None) -> str:
    while True:
        value = input(message).strip()
        if not value and default is not None:
            return default
        try:
            return datetime.strptime(value, "%H:%M").strftime("%H:%M")
        except ValueError:
            print("Enter time in HH:MM format.")


# ── status / confirmation prompts ────────────────────────────────────────────


def prompt_status(
    message: str,
    default: str | None = None,
    booking: bool = False,
) -> str:
    allowed = (
        {"Booked", "Cancelled", "Completed"} if booking else {"Active", "Expired", "Paused"}
    )
    while True:
        value = input(message).strip()
        if not value and default is not None:
            return default
        normalized = value.title()
        if normalized in allowed:
            return normalized
        print(f"Allowed values are: {', '.join(sorted(allowed))}.")


def confirm(message: str) -> bool:
    return input(message).strip().lower() in {"y", "yes"}


# ── date arithmetic ─────────────────────────────────────────────────────────


def add_months(start_date: str, months: int) -> str:
    original = datetime.strptime(start_date, "%Y-%m-%d").date()
    month = original.month - 1 + months
    year = original.year + month // 12
    month = month % 12 + 1
    days_in_month = [
        31,
        29 if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0) else 28,
        31, 30, 31, 30, 31, 31, 30, 31, 30, 31,
    ]
    day = min(original.day, days_in_month[month - 1])
    return str(date(year, month, day))


# ── display ──────────────────────────────────────────────────────────────────


def print_rows(rows: list[dict]) -> None:
    if not rows:
        print("No records found.")
        return

    headers = list(rows[0].keys())
    widths = []
    for header in headers:
        max_width = len(header)
        for row in rows:
            max_width = max(max_width, len(str(row.get(header, "-"))))
        widths.append(max_width)

    header_line = " | ".join(
        header.ljust(widths[index]) for index, header in enumerate(headers)
    )
    separator = "-+-".join("-" * widths[index] for index in range(len(headers)))
    print(header_line)
    print(separator)

    for row in rows:
        print(
            " | ".join(
                str(row.get(header, "-")).ljust(widths[index])
                for index, header in enumerate(headers)
            )
        )
