from .models import DHT11
from .serializers import DHT11Serializer
from rest_framework.decorators import api_view
from rest_framework import generics
from rest_framework.response import Response
from django.core.mail import send_mail
from django.conf import settings
import telebot


@api_view(['GET'])
def Dlist(request):
    all_data = DHT11.objects.all()
    data = DHT11Serializer(all_data, many=True).data
    return Response({'data': data})


class Dhtviews(generics.CreateAPIView):
    queryset = DHT11.objects.all()
    serializer_class = DHT11Serializer

    def perform_create(self, serializer):
        data = serializer.save()

        # Récupération de la température (temp ou temperature)
        temperature = getattr(data, 'temp', getattr(data, 'temperature', None))

        if temperature is not None and temperature > 25:
            message = f"Alerte ! Temperature = {temperature} °C"

            try:
                # 1. Envoi e-mail
                send_mail(
                    subject="Alerte Temperature",
                    message=message,
                    from_email=getattr(settings, 'EMAIL_HOST_USER', 'mvondoannaelle@gmail.com'),
                    recipient_list=["mvondoannaelle@gmail.com"],
                    fail_silently=False
                )

                # 2. Envoi Telegram
                if hasattr(settings, 'TELEGRAM_TOKEN') and hasattr(settings, 'TELEGRAM_CHAT_ID'):
                    bot = telebot.TeleBot(settings.TELEGRAM_TOKEN)
                    bot.send_message(settings.TELEGRAM_CHAT_ID, message)

            except Exception as e:
                print(f"Erreur lors de l'envoi des alertes : {e}")