from datetime import datetime, timedelta, timezone

import ulid

WIB = timezone(timedelta(hours=7), "WIB")

MONTHS = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
)


def now_wib():
    return datetime.now(WIB)


def make_order_ref(concert_ulid, created_at, seq):
    concert_ulid = str(ulid.parse(str(concert_ulid)))
    d = created_at.astimezone(WIB)
    return f"ORD_{concert_ulid}_{d.day}-{d.month}-{d.year}_{seq}"


def format_created(value):
    if not value:
        return "tidak tercatat"
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    local = value.astimezone(WIB)
    return f"{local.day} {MONTHS[local.month - 1]} {local.year}, {local.hour:02d}:{local.minute:02d} WIB"


def paginate(query, page, per_page=10):
    total = query.count()
    pages = max(1, -(-total // per_page))
    try:
        page = int(page)
    except (TypeError, ValueError):
        page = 1
    page = min(max(page, 1), pages)
    items = query.limit(per_page).offset((page - 1) * per_page).all()
    return items, page, pages, total


def page_links(page, pages):
    if pages <= 7:
        return list(range(1, pages + 1))
    wanted = sorted({1, pages, page - 1, page, page + 1})
    numbers = [n for n in wanted if 1 <= n <= pages]
    out = []
    for n in numbers:
        if out and n - out[-1] > 1:
            out.append(None)
        out.append(n)
    return out
