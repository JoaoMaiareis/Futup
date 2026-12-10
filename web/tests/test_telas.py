"""Smoke test das telas: cada rota abre com o usuário de demonstração logado. Rodar: pytest"""

import pytest
from django.test import Client

PUBLICAS = ["/entrar/", "/cadastro/", "/peladas/", "/peladas/1/", "/quadras/"]
LOGADAS = ["/", "/peladas/nova/", "/peladas/1/times/", "/peladas/1/fila/", "/minhas-peladas/",
           "/quadras/nova/", "/perfil/"]


@pytest.fixture
def logado():
    c = Client()
    c.post("/entrar/", {"email": "pedro.maia@email.com", "senha": "qualquer"})
    return c


@pytest.mark.parametrize("url", PUBLICAS)
def test_publicas_abrem(url):
    assert Client().get(url).status_code == 200


@pytest.mark.parametrize("url", LOGADAS)
def test_restritas_pedem_login(url):
    r = Client().get(url)
    assert r.status_code == 302 and r["Location"].startswith("/entrar/")


@pytest.mark.parametrize("url", LOGADAS + PUBLICAS[2:])
def test_restritas_abrem_logado(logado, url):
    assert logado.get(url).status_code == 200


def test_pelada_inexistente_404(logado):
    assert logado.get("/peladas/999/").status_code == 404


@pytest.mark.parametrize("pelada_id, texto", [
    (1, "Sem chuva prevista"), (2, "Alerta de chuva"), (3, "Sugestão de remarcar"), (4, "Sem previsão definida"),
])
def test_quatro_estados_do_clima(pelada_id, texto):
    assert texto in Client().get(f"/peladas/{pelada_id}/").content.decode()
