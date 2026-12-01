from django.db import models

class DHT11(models.Model):
    temperature = models.FloatField()
    humidity = models.FloatField()
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.temperature} °C - {self.humidity} %"

class Incident(models.Model):
    is_active = models.BooleanField(default=False)
    compteur = models.IntegerField(default=0)
    date_debut = models.DateTimeField(auto_now_add=True)

    # Accusés de réception et messages des 3 responsables
    ack_1 = models.BooleanField(default=False)
    msg_1 = models.TextField(blank=True, default="")

    ack_2 = models.BooleanField(default=False)
    msg_2 = models.TextField(blank=True, default="")

    ack_3 = models.BooleanField(default=False)
    msg_3 = models.TextField(blank=True, default="")

    def __str__(self):
        return f"Incident actif={self.is_active} | Compteur={self.compteur}"
