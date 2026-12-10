from datetime import timedelta

from django.contrib.auth.models import User
from django.db import models

MODALIDADES = [
    ("futsal", "Futsal"),
    ("sintetico", "Campo sintético"),
    ("campo", "Futebol de campo"),
    ("futevolei", "Futevôlei"),
]

JOGADORES_POR_TIME = {"futsal": 5, "sintetico": 7, "campo": 11, "futevolei": 2}

MAXIMO_DE_TIMES = {"futsal": 5, "sintetico": 5, "campo": 5, "futevolei": 7}


class Quadra(models.Model):
    nome = models.CharField(max_length=120)
    modalidade = models.CharField(max_length=20, choices=MODALIDADES)
    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=120)
    latitude = models.FloatField()
    longitude = models.FloatField()
    cadastrada_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    def __str__(self):
        return self.nome + " (" + self.cidade + ")"


class Pelada(models.Model):
    titulo = models.CharField(max_length=120)
    modalidade = models.CharField(max_length=20, choices=MODALIDADES)
    quadra = models.ForeignKey(Quadra, on_delete=models.PROTECT)
    inicio = models.DateTimeField()
    duracao_min = models.PositiveIntegerField(default=90)
    max_times = models.PositiveIntegerField(default=2)
    organizador = models.ForeignKey(User, on_delete=models.CASCADE, related_name="peladas_organizadas")
    jogadores = models.ManyToManyField(User, related_name="peladas", blank=True)
    cancelada = models.BooleanField(default=False)

    class Meta:
        ordering = ["inicio"]

    def __str__(self):
        return self.titulo

    def fim(self):
        return self.inicio + timedelta(minutes=self.duracao_min)

    def por_time(self):
        return JOGADORES_POR_TIME[self.modalidade]

    def capacidade(self):
        return self.max_times * self.por_time()

    def vagas(self):
        return self.capacidade() - self.jogadores.count()

    def esta_cheia(self):
        return self.vagas() <= 0
