from django.urls import path
from . import views
from . import api

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('latest/', views.latest_json, name='dht-latest'),
    path('incident-status/', views.incident_status, name='incident-status'),
    path('acknowledge/', views.acknowledge_incident, name='acknowledge-incident'),
    path('get/', api.Dlist, name='get_mesures'),
    path('post/', api.Dhtviews.as_view(), name='post_mesure'),
    path('api/', api.Dlist, name='json_list'),
    path('api/post/', api.Dhtviews.as_view(), name='json_post'),
]
