from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.utils import timezone
from .models import DHT11, Incident

def dashboard(request):
    latest_data = DHT11.objects.last()
    inc, _ = Incident.objects.get_or_create(id=1)
    seconds_ago = 0
    if latest_data:
        seconds_ago = int((timezone.now() - latest_data.date_creation).total_seconds())
    # ⚠️ VÉRIFIER : remplace 'dashboard.html' par le nom exact de ton fichier HTML si différent (ex: 'index.html' ou 'value.html')
    return render(request, 'dashboard.html', {
        'latest_data': latest_data,
        'seconds_ago': seconds_ago,
        'incident': inc,
    })

def latest_json(request):
    latest = DHT11.objects.last()
    if not latest:
        return JsonResponse({'temperature': None, 'humidity': None})
    return JsonResponse({
        'temperature': latest.temperature,
        'humidity': latest.humidity,
        'date_creation': latest.date_creation.isoformat(),
    })

def incident_status(request):
    inc, _ = Incident.objects.get_or_create(id=1)
    return JsonResponse({
        'is_active': inc.is_active,
        'compteur': inc.compteur,
        'ack_1': inc.ack_1,
        'msg_1': inc.msg_1,
        'ack_2': inc.ack_2,
        'msg_2': inc.msg_2,
        'ack_3': inc.ack_3,
        'msg_3': inc.msg_3,
    })

def acknowledge_incident(request):
    if request.method == 'POST':
        operateur = request.POST.get('operateur')
        message = request.POST.get('message', '').strip()
        inc, _ = Incident.objects.get_or_create(id=1)

        if operateur == '1':
            inc.ack_1 = True
            inc.msg_1 = message or "Accusé de réception Opérateur 1"
        elif operateur == '2':
            inc.ack_2 = True
            inc.msg_2 = message or "Accusé de réception Opérateur 2"
        elif operateur == '3':
            inc.ack_3 = True
            inc.msg_3 = message or "Accusé de réception Opérateur 3"

        inc.save()
    return redirect('dashboard')