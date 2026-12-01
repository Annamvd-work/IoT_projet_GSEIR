from datetime import datetime
from django.shortcuts import render, redirect
from .models import DHT11, Incident


def dashboard(request):
    inc, _ = Incident.objects.get_or_create(id=1)
    historique = request.session.get('historique_reponses', [])

    if request.method == 'POST':
        resp = request.POST.get('responsable')
        comm = request.POST.get('commentaire', '').strip()

        if resp in ['1', '2', '3'] and comm:
            # 1. On archive la réponse du responsable
            historique.insert(0, {
                'date': datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                'responsable': f"Responsable {resp}",
                'commentaire': comm,
                'alerte_num': inc.compteur,
            })
            request.session['historique_reponses'] = historique[:20]

            # 2. On clôture l'incident et on libère l'espace pour les prochaines alertes
            inc.is_active = False
            inc.compteur = 0
            inc.ack_1 = False
            inc.msg_1 = ""
            inc.ack_2 = False
            inc.msg_2 = ""
            inc.ack_3 = False
            inc.msg_3 = ""
            inc.save()

        return redirect('/dht/')

    derniere_mesure = DHT11.objects.last()
    return render(request, 'dashboard.html', {
        'incident': inc,
        'derniere_mesure': derniere_mesure,
        'historique_reponses': historique,
    })