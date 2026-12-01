import telebot
from django.conf import settings
from django.core.mail import send_mail
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
from .models import DHT11, Incident
from .serializers import DHT11Serializer  # ⚠️ VÉRIFIER : garde le nom exact de ta classe dans DHT/serializers.py

# Plage normale de température (chaîne du froid)
TEMP_MIN = 2.0
TEMP_MAX = 8.0

# ⚠️ VÉRIFIER : assure-toi que ces noms correspondent à ceux de ton settings.py (ou remplace par les valeurs entre guillemets)
TELEGRAM_TOKEN = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')
CHAT_ID_1 = str(getattr(settings, 'TELEGRAM_CHAT_ID', ''))
CHAT_ID_2 = CHAT_ID_1
CHAT_ID_3 = CHAT_ID_1

EMAIL_1 = getattr(settings, 'EMAIL_HOST_USER', '')
EMAIL_2 = EMAIL_1
EMAIL_3 = EMAIL_1

DASHBOARD_URL = "https://annamvd.pythonanywhere.com/dht/"

def envoyer_alerte(destinataires_tg, destinataires_mail, sujet, message):
    # 1. Envoi via Telegram
    try:
        if TELEGRAM_TOKEN:
            bot = telebot.TeleBot(TELEGRAM_TOKEN)
            for chat_id in destinataires_tg:
                if chat_id:
                    bot.send_message(chat_id, message)
    except Exception as e:
        print(f"Erreur Telegram : {e}")

    # 2. Envoi via Gmail
    try:
        if getattr(settings, 'EMAIL_HOST_USER', None):
            emails_valides = [e for e in destinataires_mail if e]
            if emails_valides:
                send_mail(
                    sujet,
                    message,
                    settings.EMAIL_HOST_USER,
                    emails_valides,
                    fail_silently=True,
                )
    except Exception as e:
        print(f"Erreur Email : {e}")

@api_view(['GET'])
def Dlist(request):
    all_data = DHT11.objects.all()
    data = DHT11Serializer(all_data, many=True).data
    return Response({'data': data})

class Dhtviews(APIView):
    def get(self, request):
        all_data = DHT11.objects.all()
        data = DHT11Serializer(all_data, many=True).data
        return Response({'data': data})

    def post(self, request):
        serializer = DHT11Serializer(data=request.data)
        if serializer.is_valid():
            mesure = serializer.save()
            temp = mesure.temperature

            # Récupérer ou créer l'enregistrement unique de suivi d'incident
            inc, _ = Incident.objects.get_or_create(id=1)

            # Cas 1 : Température anormale (hors de [TEMP_MIN, TEMP_MAX])
            if temp < TEMP_MIN or temp > TEMP_MAX:
                inc.is_active = True
                inc.compteur += 1
                inc.save()

                # Si aucun responsable n'a encore accusé réception, on applique l'escalade
                if not (inc.ack_1 or inc.ack_2 or inc.ack_3):
                    msg = (
                        f"🚨 ALERTE CHAÎNE DU FROID (Incident #{inc.compteur})\n"
                        f"Température relevée : {temp} °C (Plage : {TEMP_MIN}°C - {TEMP_MAX}°C)\n"
                        f"Humidité : {mesure.humidity} %\n"
                        f"👉 Accusez réception ici : {DASHBOARD_URL}"
                    )
                    sujet = f"Alerte Température ({temp}°C) - Incident #{inc.compteur}"

                    if 1 <= inc.compteur <= 3:
                        envoyer_alerte([CHAT_ID_1], [EMAIL_1], sujet, msg + "\n[Niveau 1 : Responsable 1]")
                    elif 4 <= inc.compteur <= 6:
                        envoyer_alerte([CHAT_ID_1, CHAT_ID_2], [EMAIL_1, EMAIL_2], sujet, msg + "\n[Niveau 2 : Responsables 1 & 2]")
                    else:  # compteur >= 7
                        envoyer_alerte([CHAT_ID_1, CHAT_ID_2, CHAT_ID_3], [EMAIL_1, EMAIL_2, EMAIL_3], sujet, msg + "\n[Niveau 3 : Responsables 1, 2 & 3]")

            # Cas 2 : Température revenue à la normale -> réinitialisation complète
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

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)