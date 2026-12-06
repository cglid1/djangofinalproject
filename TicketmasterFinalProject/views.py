from datetime import datetime

import requests
from django.conf import settings
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import SavedEvent

EVENTS_URL = "https://app.ticketmaster.com/discovery/v2/events.json"
VENUE_URL = "https://app.ticketmaster.com/discovery/v2/venues"
SAVE_FIELDS = ["name", "url", "image_url", "venue_id", "venue_name",
               "address", "city_state", "date", "time"]



def best_image(images):
    if not images:
        return ""
    best = max(images, key=lambda i: (i.get("width") or 0) * (i.get("height") or 0))
    return best.get("url", "")


def format_date(local_date):
    if not local_date:
        return "Date TBA"
    return datetime.strptime(local_date, "%Y-%m-%d").strftime("%a %b %d %Y")


def format_time(local_time):
    if not local_time:
        return "Time TBA"
    hours, minutes = (int(x) for x in local_time.split(":")[:2])
    period = "PM" if hours >= 12 else "AM"
    return f"{hours % 12 or 12}:{minutes:02d} {period}"


def parse_event(ev):
    venue = (ev.get("_embedded", {}).get("venues") or [{}])[0]
    start = ev.get("dates", {}).get("start", {})
    city = venue.get("city", {}).get("name", "")
    state = venue.get("state", {}).get("name", "")
    return {
        "tm_id": ev["id"],
        "name": ev["name"],
        "url": ev.get("url", ""),
        "image_url": best_image(ev.get("images")),
        "venue_id": venue.get("id", ""),
        "venue_name": venue.get("name", ""),
        "address": venue.get("address", {}).get("line1", ""),
        "city_state": f"{city}, {state}",
        "date": format_date(start.get("localDate")),
        "time": format_time(start.get("localTime")),
    }



def search(request):
    genre = request.GET.get("genre", "").strip()
    city = request.GET.get("city", "").strip()
    searched = "genre" in request.GET or "city" in request.GET
    events, error = [], None

    if searched:
        if not genre and not city:
            error = "Search term and city cannot be empty. Please enter a search term and a city."
        elif not genre:
            error = "Search term cannot be empty. Please enter a search term."
        elif not city:
            error = "City cannot be empty. Please enter a city."
        else:
            try:
                resp = requests.get(
                    EVENTS_URL,
                    params={
                        "apikey": settings.TICKETMASTER_API_KEY,
                        "classificationName": genre,
                        "city": city,
                        "sort": "date,asc",
                    },
                    timeout=10,
                )
                resp.raise_for_status()
                raw = resp.json().get("_embedded", {}).get("events", [])
                events = [parse_event(e) for e in raw]
            except requests.RequestException:
                error = "Something went wrong contacting Ticketmaster. Please try again."

    return render(request, "tickets/search.html", {
        "events": events,
        "error": error,
        "searched": searched,
        "genre": genre,
        "city": city,
        "saved_ids": set(SavedEvent.objects.values_list("tm_id", flat=True)),
    })


def venue_info(request, venue_id):
    try:
        resp = requests.get(
            f"{VENUE_URL}/{venue_id}.json",
            params={"apikey": settings.TICKETMASTER_API_KEY},
            timeout=10,
        )
        resp.raise_for_status()
        return JsonResponse(resp.json())
    except requests.RequestException:
        return JsonResponse({"error": "unavailable"}, status=502)



@require_POST
def save_event(request):  # Create
    p = request.POST
    SavedEvent.objects.get_or_create(
        tm_id=p["tm_id"],
        defaults={f: p.get(f, "") for f in SAVE_FIELDS},
    )
    return redirect("saved")


def saved(request):  # Read
    return render(request, "TicketmasterFinalProject/tickets/saved.html",
                  {"events": SavedEvent.objects.order_by("-created_at")})


def edit_event(request, pk):  # Update
    ev = get_object_or_404(SavedEvent, pk=pk)
    if request.method == "POST":
        ev.notes = request.POST.get("notes", "").strip()
        ev.save()
        return redirect("saved")
    return render(request, "TicketmasterFinalProject/tickets/edit.html", {"event": ev})


@require_POST
def delete_event(request, pk):  # Delete
    get_object_or_404(SavedEvent, pk=pk).delete()
    return redirect("saved")
