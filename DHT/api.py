import os
import requests
from django.conf import settings
from django.core.mail import send_mail
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import DHT11, Incident
from .serializers import DHT11Serializer

TEMP_MIN = 2.0
TEMP_MAX = 8.0
DASHBOARD_URL = "https://annamvd.pythonanywhere.com/dht/"

TELEGRAM_TOKEN = getattr(settings, 'TELEGRAM_TOKEN', '')
CHAT_ID_1 = str(getattr(settings, 'TELEGRAM_CHAT_ID', ''))
CHAT_ID_2 = CHAT_ID_1
CHAT_ID_3 = CHAT_ID_1

EMAIL_1 = getattr(settings, 'EMAIL_HOST_USER', '')
EMAIL_2 = EMAIL_1
EMAIL_3 = EMAIL_1


def envoyer_telegram(chat_ids, message):
    if not TELEGRAM_TOKEN:
        return "TELEGRAM_TOKEN manquant dans settings.py"
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    proxies = None
    if "PYTHONANYWHERE_DOMAIN" in os.environ:
        proxies = {
            "http": "http://proxy.server:3128",
            "https": "http://proxy.server:3128",
        }
    resultats = []
    for cid in chat_ids:
        if cid:
            try:
                r = requests.post(
                    url,
                    json={"chat_id": cid, "text": message},
                    proxies=proxies,
                    timeout=10,
                )
                resultats.append(f"Telegram {cid}: HTTP {r.status_code} - {r.text}")
            except Exception as e:
                resultats.append(f"Erreur Telegram {cid}: {e}")
    return " | ".join(resultats)


def envoyer_email(emails, sujet, message):
    destinataires = [e for e in emails if e]
    if not destinataires:
        return "Aucun email configuré"
    try:
        send_mail(
            subject=sujet,
            message=message,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=destinataires,
            fail_silently=False,
        )
        return f"Email envoyé à {destinataires}"
    except Exception as e:
        return f"Erreur Email: {e}"


def envoyer_alerte(chat_ids, emails, sujet, message):
    res_tg = envoyer_telegram(chat_ids, message)
    res_mail = envoyer_email(emails, sujet, message)
    return {"telegram": res_tg, "email": res_mail}


@api_view(['GET'])
def Dlist(request):
    all_data = DHT11.objects.all()
    data = DHT11Serializer(all_data, many=True).data
    return Response({'data': data})


class Dhtviews(generics.ListCreateAPIView):
    queryset = DHT11.objects.all()
    serializer_class = DHT11Serializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            mesure = serializer.save()
            temp = mesure.temperature
            debug_alertes = "Température normale (aucune alerte envoyée)"

            inc, _ = Incident.objects.get_or_create(id=1)

            if temp < TEMP_MIN or temp > TEMP_MAX:
                inc.is_active = True
                inc.compteur += 1
                inc.save()

                if not (inc.ack_1 or inc.ack_2 or inc.ack_3):
                    msg = (
                        f"🚨 ALERTE CHAÎNE DU FROID (Incident #{inc.compteur})\n"
                        f"Température relevée : {temp} °C (Plage : {TEMP_MIN}°C - {TEMP_MAX}°C)\n"
                        f"Humidité : {mesure.humidity} %\n"
                        f"👉 Accusez réception ici : {DASHBOARD_URL}"
                    )
                    sujet = f"Alerte Température ({temp}°C) - Incident #{inc.compteur}"

                    if 1 <= inc.compteur <= 3:
                        debug_alertes = envoyer_alerte([CHAT_ID_1], [EMAIL_1], sujet, msg + "\n[Niveau 1 : Responsable 1]")
                    elif 4 <= inc.compteur <= 6:
                        debug_alertes = envoyer_alerte([CHAT_ID_1, CHAT_ID_2], [EMAIL_1, EMAIL_2], sujet, msg + "\n[Niveau 2 : Responsables 1 & 2]")
                    else:
                        debug_alertes = envoyer_alerte([CHAT_ID_1, CHAT_ID_2, CHAT_ID_3], [EMAIL_1, EMAIL_2, EMAIL_3], sujet, msg + "\n[Niveau 3 : Responsables 1, 2 & 3]")
                else:
                    debug_alertes = "Incident déjà acquitté (ack actif) : envoi d'alerte suspendu"
            else:
                if inc.is_active or inc.compteur > 0:
                    inc.is_active = False
                    inc.compteur = 0
                    inc.ack_1 = False
                    inc.msg_1 = ""
                    inc.ack_2 = False
                    inc.msg_2 = ""
                    inc.ack_3 = False
                    inc.msg_3 = ""
                    inc.save()

            reponse_data = dict(serializer.data)
            reponse_data["alertes_debug"] = debug_alertes
            return Response(reponse_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)