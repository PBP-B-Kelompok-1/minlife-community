import html
import re
from datetime import date

import nh3
from django.http import Http404
from django.utils import timezone

from .models import JournalEntry


MONTHS_SHORT = [
    "", "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
    "Jul", "Agu", "Sep", "Okt", "Nov", "Des",
]


ALLOWED_TAGS = {"p", "br", "div", "b", "strong", "i", "em", "u", "ul", "ol", "li", "blockquote"}
MAX_LENGTH = 50000


def parse_date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise Http404
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise Http404


def clean_html(raw):
    return nh3.clean(raw, tags=ALLOWED_TAGS, attributes={})


def plain_text(raw):
    spaced = re.sub(r"</(p|div|li|blockquote)>|<br\s*/?>", " ", raw, flags=re.I)
    text = html.unescape(nh3.clean(spaced, tags=set()))
    return " ".join(text.split())


def entry_data(entry):
    text = plain_text(entry.content)
    local = timezone.localtime(entry.updated_at)
    return {
        "date": entry.date.isoformat(),
        "snippet": text if len(text) <= 140 else text[:137].rstrip() + "...",
        "visibility": entry.visibility,
        "updated": f"{local.day} {MONTHS_SHORT[local.month]}, {local:%H:%M}",
    }


def entry_detail_data(day, entry):
    if entry is None:
        return {"date": day.isoformat(), "exists": False, "content": "", "visibility": "private"}
    return {**entry_data(entry), "exists": True, "content": entry.content}


def read_month(params, today):
    try:
        year = int(params.get("year", today.year))
        month = int(params.get("month", today.month))
        if not 1900 <= year <= 2200:
            raise ValueError
        date(year, month, 1)
    except ValueError:
        return today.year, today.month
    return year, month


def validate_entry_payload(payload):
    if not isinstance(payload, dict):
        raise ValueError("Data tidak valid.")

    content = payload.get("content", "")
    visibility = payload.get("visibility", JournalEntry.Visibility.PRIVATE)
    if not isinstance(content, str) or visibility not in JournalEntry.Visibility.values:
        raise ValueError("Data tidak valid.")
    if len(content) > MAX_LENGTH:
        raise ValueError("Entry terlalu panjang.")

    content = clean_html(content)
    if not plain_text(content):
        raise ValueError("Isi entry tidak boleh kosong.")

    return {"content": content, "visibility": visibility}
