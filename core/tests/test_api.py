import pytest
from django.core.management import call_command
from django.test import Client

from core.models import Pelada

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def dados(monkeypatch):
    monkeypatch.setattr("core.clima.buscar_previsao", lambda *args: None)
    call_command("popular_demo")


def test_lista_peladas():
    r = Client().get("/api/v1/peladas/")
    assert r.status_code == 200
    assert len(r.json()["peladas"]) == 5


def test_filtro_por_modalidade():
    r = Client().get("/api/v1/peladas/?modalidade=futsal")
    titulos = [p["titulo"] for p in r.json()["peladas"]]
    assert titulos == ["Pelada de sábado", "Fut de terça"]


def test_detalhe_da_pelada():
    pelada = Pelada.objects.get(titulo="Racha da quinta")
    r = Client().get("/api/v1/peladas/" + str(pelada.id) + "/")
    assert r.status_code == 200
    assert r.json()["vagas"] == 0


def test_pelada_que_nao_existe():
    assert Client().get("/api/v1/peladas/9999/").status_code == 404


def test_so_aceita_get():
    assert Client().post("/api/v1/peladas/").status_code == 405


def test_clima_da_pelada():
    pelada = Pelada.objects.get(titulo="Pelada de sábado")
    r = Client().get("/api/v1/peladas/" + str(pelada.id) + "/clima/")
    assert r.status_code == 200
    assert r.json()["estado"] == "sem_previsao"


def test_lista_quadras():
    r = Client().get("/api/v1/quadras/?cidade=Taguatinga")
    assert [q["nome"] for q in r.json()["quadras"]] == ["Ginásio Taguatinga"]
