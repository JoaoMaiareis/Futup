import pytest
from django.core.management import call_command
from django.test import Client

from core.models import Pelada, Quadra

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def dados(monkeypatch):
    monkeypatch.setattr("core.clima.buscar_previsao", lambda *args: None)
    call_command("popular_demo")


@pytest.fixture
def logado():
    c = Client()
    c.login(username="pedro.maia@email.com", password="futup123")
    return c


def id_da(titulo):
    return str(Pelada.objects.get(titulo=titulo).id)


@pytest.mark.parametrize("url", ["/entrar/", "/cadastro/", "/peladas/", "/quadras/"])
def test_paginas_publicas_abrem(url):
    assert Client().get(url).status_code == 200


@pytest.mark.parametrize("url", ["/", "/peladas/nova/", "/minhas-peladas/", "/quadras/nova/", "/perfil/"])
def test_paginas_restritas_pedem_login(url):
    r = Client().get(url)
    assert r.status_code == 302
    assert r["Location"].startswith("/entrar/")


@pytest.mark.parametrize("url", ["/", "/peladas/", "/peladas/nova/", "/minhas-peladas/", "/quadras/", "/quadras/nova/", "/perfil/"])
def test_paginas_abrem_logado(logado, url):
    assert logado.get(url).status_code == 200


def test_detalhes_da_pelada(logado):
    r = logado.get("/peladas/" + id_da("Pelada de sábado") + "/")
    assert "Pelada de sábado" in r.content.decode()


def test_pelada_que_nao_existe(logado):
    assert logado.get("/peladas/9999/").status_code == 404


def test_login_com_senha_errada():
    r = Client().post("/entrar/", {"email": "pedro.maia@email.com", "senha": "errada"}, follow=True)
    assert "E-mail ou senha incorretos" in r.content.decode()


def test_cadastro_cria_conta_e_entra():
    c = Client()
    c.post("/cadastro/", {"nome": "Teste", "email": "teste@email.com", "senha": "senha12345", "senha2": "senha12345"})
    assert c.get("/").status_code == 200


def test_criar_pelada(logado):
    quadra = Quadra.objects.get(nome="Quadra Central")
    logado.post("/peladas/nova/", {"titulo": "Nova", "modalidade": "futsal", "quadra": quadra.id,
                                   "inicio": "2099-01-01T10:00", "duracao_min": 60, "max_times": 2})
    assert Pelada.objects.filter(titulo="Nova").exists()


def test_criar_pelada_com_quadra_errada(logado):
    quadra = Quadra.objects.get(nome="Areia do Lago")
    r = logado.post("/peladas/nova/", {"titulo": "Nova", "modalidade": "futsal", "quadra": quadra.id,
                                       "inicio": "2099-01-01T10:00", "duracao_min": 60, "max_times": 2})
    assert "Essa quadra não é dessa modalidade" in r.content.decode()


def test_pelada_cheia(logado):
    r = logado.post("/peladas/" + id_da("Racha da quinta") + "/entrar/", follow=True)
    assert "Pelada cheia" in r.content.decode()


def test_entrar_e_sair_da_pelada(logado):
    pelada = Pelada.objects.get(titulo="Fut de terça")
    logado.post("/peladas/" + str(pelada.id) + "/entrar/")
    assert pelada.jogadores.filter(username="pedro.maia@email.com").exists()
    logado.post("/peladas/" + str(pelada.id) + "/sair/")
    assert not pelada.jogadores.filter(username="pedro.maia@email.com").exists()


def test_so_organizador_cancela(logado):
    logado.post("/peladas/" + id_da("Racha da quinta") + "/cancelar/")
    assert not Pelada.objects.get(titulo="Racha da quinta").cancelada


def test_quadra_repetida(logado):
    r = logado.post("/quadras/nova/", {"nome": "Outra", "modalidade": "futsal", "cidade": "Brasília",
                                       "endereco": "SQN 208, Bloco A", "latitude": -15.7802, "longitude": -47.8830})
    assert "Essa quadra já está cadastrada" in r.content.decode()


@pytest.mark.parametrize("chance, texto", [
    (10, "Sem chuva prevista"), (30, "Alerta de chuva"), (70, "Sugestão de remarcar"), (None, "Sem previsão definida"),
])
def test_quatro_estados_do_clima(logado, monkeypatch, chance, texto):
    horas = None if chance is None else [{"hora": "16:00", "prob": chance, "mm": 0.0}]
    monkeypatch.setattr("core.clima.buscar_previsao", lambda *args: horas)
    r = logado.get("/peladas/" + id_da("Pelada de sábado") + "/")
    assert texto in r.content.decode()
