import json
import paho.mqtt.client as mqtt
from django.core.management.base import BaseCommand
from DHT.models import DHT11

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("MQTT connecté")
        client.subscribe("sensors/test/dht11")
        client.subscribe("sensors/esp8266-001/dht11")
    else:
        print(f"Échec de connexion, code : {rc}")

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        temp = payload.get("temperature")
        hum = payload.get("humidity")

        if temp is not None and hum is not None:
            DHT11.objects.create(temperature=temp, humidity=hum)
            print(f"Donnée enregistrée : {temp}°C / {hum}%")
    except Exception as e:
        print(f"Erreur lors du traitement du message : {e}")

class Command(BaseCommand):
    help = "Lance le subscriber MQTT"

    def handle(self, *args, **options):
        client = mqtt.Client()
        client.on_connect = on_connect
        client.on_message = on_message
        client.connect("127.0.0.1", 1883, 60)
        client.loop_forever()