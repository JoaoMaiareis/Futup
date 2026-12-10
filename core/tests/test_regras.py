from core import regras
from core.models import Pelada


def h(prob, mm=0.0):
    return {"hora": "16:00", "prob": prob, "mm": mm}


def test_sem_previsao():
    assert regras.avaliar_clima(None)["estado"] == "sem_previsao"
    assert regras.avaliar_clima([])["estado"] == "sem_previsao"


def test_sem_chuva():
    assert regras.avaliar_clima([h(10), h(24)])["estado"] == "sem_chuva"


def test_alerta():
    assert regras.avaliar_clima([h(10), h(30)])["estado"] == "alerta"


def test_remarcar():
    assert regras.avaliar_clima([h(60)])["estado"] == "remarcar"
    assert regras.avaliar_clima([h(40, 8.0)])["estado"] == "remarcar"


def test_capacidade_pela_modalidade():
    assert Pelada(modalidade="futsal", max_times=5).capacidade() == 25
    assert Pelada(modalidade="sintetico", max_times=2).capacidade() == 14
    assert Pelada(modalidade="campo", max_times=2).capacidade() == 22
    assert Pelada(modalidade="futevolei", max_times=7).capacidade() == 14
