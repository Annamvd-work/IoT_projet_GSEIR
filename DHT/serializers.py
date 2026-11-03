from rest_framework import serializers
from .models import DHT11
class DHT11Serializer(serializers.ModelSerializer):
    class Meta:
        model = DHT11
        fields = ["id", "temperature", "humidity", "date_creation"]
        read_only_fields =  ["id", "date_creation"]