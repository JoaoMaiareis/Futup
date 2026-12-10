"""
Regras de negócio puras do Futup (README, seção 2).

Funções sem banco e sem Django: recebem dados simples e devolvem resultado.
core/services.py usa estas funções; ao trocar o mock pelo banco, continue
chamando-as (from core import regras) em vez de reescrever as regras.
Por serem puras, são fáceis de testar com pytest.
"""

import math

# ---------------------------------------------------------------- modalidades

MODALIDADES = {
    "futsal": {"nome": "Futsal", "por_time": 5, "max_times": 5},
    "sintetico": {"nome": "Campo sintético", "por_time": 7, "max_times": 5},
    "campo": {"nome": "Futebol de campo", "por_time": 11, "max_times": 5},
    "futevolei": {"nome": "Futevôlei", "por_time": 2, "max_times": 7},
}

LETRAS = "ABCDEFG"


def capacidade(modalidade, max_times=None):
    """Capacidade em pessoas = nº de times × jogadores por time."""
    m = MODALIDADES[modalidade]
    times = m["max_times"] if max_times is None else min(max_times, m["max_times"])
    return times * m["por_time"]


def minimo_ideal(modalidade):
    """Mínimo ideal: 2 times completos (não impede a pelada)."""
    return 2 * MODALIDADES[modalidade]["por_time"]


# ---------------------------------------------------------------- fila

def aplicar_resultado(fila, gols_a, gols_b):
    """
    Devolve (nova_fila, vencedor). Jogam fila[0] x fila[1].
    - quem ganha continua (vai para a posição 1);
    - quem perde vai para o fim da fila;
    - empate: os dois vão para o fim, em ordem alfabética.
    """
    if len(fila) < 2:
        raise ValueError("É preciso pelo menos 2 times na fila.")
    if gols_a < 0 or gols_b < 0:
        raise ValueError("Gols não podem ser negativos.")
    a, b, resto = fila[0], fila[1], list(fila[2:])
    if gols_a > gols_b:
        return [a] + resto + [b], a
    if gols_b > gols_a:
        return [b] + resto + [a], b
    return resto + sorted([a, b]), None


def times_descansando(fila):
    """Times que não estão jogando: posição 3 em diante da fila."""
    return list(fila[2:])


def pode_substituir(fila, time_do_substituto):
    """Reposição: só quem está descansando (posição 3+) pode entrar."""
    return time_do_substituto in times_descansando(fila)


# ---------------------------------------------------------------- clima

CHUVA_FRACA_MAX = 2.5   # mm/h (abaixo disso é fraca)
CHUVA_FORTE_MIN = 7.6   # mm/h (a partir disso é forte)

SEM_CHUVA = "sem_chuva"
ALERTA = "alerta"
REMARCAR = "remarcar"
SEM_PREVISAO = "sem_previsao"


def intensidade(mm_h):
    if mm_h >= CHUVA_FORTE_MIN:
        return "forte"
    if mm_h >= CHUVA_FRACA_MAX:
        return "moderada"
    return "fraca"


def avaliar_clima(horas):
    """
    horas: lista de {"hora": "16:00", "prob": int 0..100, "mm": float} cobrindo
    todas as horas que a pelada toca. None ou lista vazia = sem previsão.

    - alerta: prob >= 25% em alguma hora;
    - remarcar: prob >= 50% com >= 30 min de chuva (intervalo da API = 1 h,
      então basta 1 hora com prob >= 50%);
    - remarcar (chuva forte): chuva forte com prob >= 40%.
    """
    if not horas:
        return {"estado": SEM_PREVISAO, "prob_max": None, "motivo": "Sem previsão definida."}
    prob_max = max(h["prob"] for h in horas)
    if any(h["prob"] >= 50 for h in horas):
        return {"estado": REMARCAR, "prob_max": prob_max,
                "motivo": "Chance de chuva de 50% ou mais durante a pelada."}
    if any(h["prob"] >= 40 and h["mm"] >= CHUVA_FORTE_MIN for h in horas):
        return {"estado": REMARCAR, "prob_max": prob_max,
                "motivo": "Previsão de chuva forte com 40% ou mais de chance."}
    if prob_max >= 25:
        return {"estado": ALERTA, "prob_max": prob_max,
                "motivo": "Chance de chuva de 25% ou mais em alguma hora da pelada."}
    return {"estado": SEM_CHUVA, "prob_max": prob_max, "motivo": "Sem chuva prevista."}


# ---------------------------------------------------------------- quadras

DISTANCIA_DUPLICADA_M = 50  # "algumas dezenas de metros" — valor a confirmar pelo grupo


def distancia_m(lat1, lon1, lat2, lon2):
    """Distância em metros entre dois pontos (fórmula de Haversine)."""
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def _normalizar(texto):
    return " ".join(texto.lower().replace(",", " ").replace(".", " ").split())


def quadra_duplicada(nova, existentes):
    """Devolve a quadra existente duplicada (coordenadas próximas E mesmo endereço/cidade) ou None."""
    for q in existentes:
        mesmo_endereco = (_normalizar(q["endereco"]) == _normalizar(nova["endereco"])
                          and _normalizar(q["cidade"]) == _normalizar(nova["cidade"]))
        perto = distancia_m(q["lat"], q["lon"], nova["lat"], nova["lon"]) <= DISTANCIA_DUPLICADA_M
        if mesmo_endereco and perto:
            return q
    return None
