from django.urls import path

from . import views

urlpatterns = [
    path("quadras/", views.lista_quadras),
    path("peladas/", views.lista_peladas),
    path("peladas/<int:pelada_id>/", views.detalhe_pelada),
    path("peladas/<int:pelada_id>/clima/", views.clima_pelada),
]
