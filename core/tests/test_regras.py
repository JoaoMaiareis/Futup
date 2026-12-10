"""Testes das regras puras (core/regras.py). Rodar: pytest"""

import pytest

from core import regras


# ---------------------------------------------------------------- capacidade

@pytest.mark.parametrize("mod, esperado", [
    ("futsal", 25), ("sintetico", 35), ("campo", 55), ("futevolei", 14),
])
def test_capacidade_maxima_por_modalidade(mod, esperado):
    assert regras.capacidade(mod) == esperado


def test_capacidade_respeita_times_escolhidos_e_limite():
    assert regras.capacidade("futsal", 3) == 15
    assert regras.capacidade("futsal", 9) == 25  # não passa do limite de 5 times


# ---------------------------------------------------------------- fila

def test_exemplo_do_readme():
    # A x B, B perde e vai ao fim, entra C; A ganha de novo, C vai ao fim, entra D.
    fila, v = regras.aplicar_resultado(["A", "B", "C", "D"], 2, 1)
    assert (fila, v) == (["A", "C", "D", "B"], "A")
    fila, v = regras.aplicar_resultado(fila, 1, 0)
    assert fila == ["A", "D", "B", "C"]


def test_time_b_vence_e_fica():
    assert regras.aplicar_resultado(["A", "B", "C"], 0, 2) == (["B", "C", "A"], "B")


def test_empate_vao_os_dois_para_o_fim_em_ordem_alfabetica():
    assert regras.aplicar_resultado(["C", "A", "B", "D"], 1, 1) == (["B", "D", "A", "C"], None)


def test_fila_com_dois_times():
    assert regras.aplicar_resultado(["A", "B"], 0, 1) == (["B", "A"], "B")


def test_fila_invalida():
    with pytest.raises(ValueError):
        regras.aplicar_resultado(["A"], 1, 0)
    with pytest.raises(ValueError):
        regras.aplicar_resultado(["A", "B"], -1, 0)


def test_reposicao_so_quem_descansa():
    fila = ["A", "B", "C", "D"]
    assert regras.times_descansando(fila) == ["C", "D"]
    assert regras.pode_substituir(fila, "C")
    assert not regras.pode_substituir(fila, "B")


# ---------------------------------------------------------------- clima

def h(prob, mm=0.0):
    return {"hora": "16:00", "prob": prob, "mm": mm}


@pytest.mark.parametrize("horas, estado", [
    (None, regras.SEM_PREVISAO),
    ([], regras.SEM_PREVISAO),
    ([h(10), h(24)], regras.SEM_CHUVA),
    ([h(10), h(25, 0.3)], regras.ALERTA),          # inclusive chuva fraca
    ([h(49, 5.0)], regras.ALERTA),
    ([h(50)], regras.REMARCAR),
    ([h(40, 7.6)], regras.REMARCAR),               # chuva forte com 40%
    ([h(39, 9.0)], regras.ALERTA),                 # forte, mas só 39%
])
def test_avaliar_clima(horas, estado):
    assert regras.avaliar_clima(horas)["estado"] == estado


@pytest.mark.parametrize("mm, nome", [(0.5, "fraca"), (2.5, "moderada"), (7.59, "moderada"), (7.6, "forte")])
def test_intensidade(mm, nome):
    assert regras.intensidade(mm) == nome


# ---------------------------------------------------------------- quadras

BASE = {"endereco": "SQN 208, Bloco A", "cidade": "Brasília", "lat": -15.7801, "lon": -47.8829}


def test_quadra_duplicada_perto_e_mesmo_endereco():
    nova = {**BASE, "endereco": "sqn 208 bloco a", "lat": -15.7802, "lon": -47.8830}
    assert regras.quadra_duplicada(nova, [BASE]) is BASE


def test_mesmo_endereco_mas_longe_nao_e_duplicada():
    assert regras.quadra_duplicada({**BASE, "lat": -15.79}, [BASE]) is None


def test_perto_mas_outro_endereco_nao_e_duplicada():
    assert regras.quadra_duplicada({**BASE, "endereco": "SQN 209"}, [BASE]) is None
