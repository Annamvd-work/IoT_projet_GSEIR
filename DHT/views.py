from django.shortcuts import render
from django.http import JsonResponse
from .models import DHT11

def dashboard(request):
    last = DHT11.objects.order_by('-date_creation').first()

    context = {
        'latest_data' : last,
    }# Rend juste la page; les données sont chargées via JS
    return render(request, "dashboard.html", context)

def latest_json(request):
    # Fournit la dernière mesure en JSON (sans passer par api.py)
    last = DHT11.objects.order_by('-date_creation').values('temperature', 'humidity', 'date_creation').first()
    if not last:
        return JsonResponse({"detail": "no data"}, status=404)
    return JsonResponse({
        "temperature": last["temperature"],
        "humidity":    last["humidity"],
        "timestamp":   last["date_creation"].isoformat() if last["date_creation"] else "N/A"
    })
