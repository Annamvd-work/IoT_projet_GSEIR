import json
from datetime import datetime
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from .models import DHT11, Incident


def _cloturer_et_archiver(request, inc, resp, comm):
    historique = request.session.get('historique_reponses', [])
    historique.insert(0, {
        'date': datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
        'responsable': f"Responsable {resp}",
        'commentaire': comm,
        'alerte_num': inc.compteur,
    })
    request.session['historique_reponses'] = historique[:20]

    inc.is_active = False
    inc.compteur = 0
    inc.ack_1 = False
    inc.msg_1 = ""
    inc.ack_2 = False
    inc.msg_2 = ""
    inc.ack_3 = False
    inc.msg_3 = ""
    inc.save()


def dashboard(request):
    inc, _ = Incident.objects.get_or_create(id=1)

    if request.method == 'POST':
        resp = str(request.POST.get('responsable', '')).strip()
        comm = str(request.POST.get('commentaire', '')).strip()
        if resp in ['1', '2', '3'] and comm:
            _cloturer_et_archiver(request, inc, resp, comm)
        return redirect('/dht/')

    derniere_mesure = DHT11.objects.last()
    historique = request.session.get('historique_reponses', [])
    return render(request, 'dashboard.html', {
        'incident': inc,
        'derniere_mesure': derniere_mesure,
        'historique_reponses': historique,
    })


def latest_json(request):
    m = DHT11.objects.last()
    if not m:
        return JsonResponse({'temperature': None, 'humidity': None, 'date_creation': None})
    return JsonResponse({
        'id': m.id,
        'temperature': getattr(m, 'temperature', getattr(m, 'temp', None)),
        'humidity': getattr(m, 'humidity', getattr(m, 'hum', None)),
        'date_creation': str(getattr(m, 'date_creation', getattr(m, 'dt', ''))),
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


@csrf_exempt
def acknowledge_incident(request):
    inc, _ = Incident.objects.get_or_create(id=1)
    if request.method == 'POST':
        if request.content_type and 'application/json' in request.content_type:
            try:
                data = json.loads(request.body.decode('utf-8'))
            except Exception:
                data = {}
        else:
            data = request.POST

        resp = str(data.get('responsable') or data.get('level') or '1').strip()
        comm = str(data.get('commentaire') or data.get('message') or 'Acquitté').strip()

        if resp in ['1', '2', '3'] and comm:
            _cloturer_et_archiver(request, inc, resp, comm)
            if request.content_type and 'application/json' in request.content_type:
                return JsonResponse({'status': 'ok', 'is_active': False, 'compteur': 0})

    return redirect('/dht/')