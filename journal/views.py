import calendar
import json

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from .entry_data import (
    entry_data,
    entry_detail_data,
    parse_date,
    read_month,
    validate_entry_payload,
)
from .models import JournalEntry

MONTHS = [
    "", "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]
WEEKDAYS = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

def shift_month(year, month, step):
    index = year * 12 + (month - 1) + step
    return {"year": index // 12, "month": index % 12 + 1}


@login_required
def show_journal(request):
    today = timezone.localdate()
    year, month = read_month(request.GET, today)

    weeks = calendar.Calendar(firstweekday=0).monthdatescalendar(year, month)
    start, end = weeks[0][0], weeks[-1][-1]

    # cuma ambil entry yang kelihatan di grid bulan ini
    rows = JournalEntry.objects.filter(user=request.user, date__range=(start, end))
    entries = {e.date.isoformat(): entry_data(e) for e in rows}

    grid = [
        [
            {
                "iso": d.isoformat(),
                "day": d.day,
                "in_month": d.month == month,
                "is_today": d == today,
                "has_entry": d.isoformat() in entries,
            }
            for d in week
        ]
        for week in weeks
    ]

    return render(request, "journal/calendar.html", {
        "weeks": grid,
        "weekdays": WEEKDAYS,
        "entries": entries,
        "year": year,
        "month": month,
        "month_name": MONTHS[month],
        "today": today.isoformat(),
        "prev": shift_month(year, month, -1),
        "next": shift_month(year, month, 1),
        "this_month": {"year": today.year, "month": today.month},
    })


@require_http_methods(["GET", "POST", "DELETE"])
def entry_detail(request, date_str):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Sesi habis, silakan login lagi."}, status=401)

    day = parse_date(date_str)
    entry = JournalEntry.objects.filter(user=request.user, date=day).first()

    if request.method == "GET":
        return JsonResponse(entry_detail_data(day, entry))

    if request.method == "DELETE":
        if entry is None:
            return JsonResponse({"error": "Entry tidak ditemukan."}, status=404)
        entry.delete()
        return JsonResponse(entry_detail_data(day, None))

    try:
        payload = json.loads(request.body or b"{}")
    except ValueError:
        payload = None

    try:
        values = validate_entry_payload(payload)
    except ValueError as error:
        return JsonResponse({"error": str(error)}, status=400)

    entry, created = JournalEntry.objects.update_or_create(
        user=request.user,
        date=day,
        defaults=values,
    )
    return JsonResponse(entry_detail_data(day, entry), status=201 if created else 200)
