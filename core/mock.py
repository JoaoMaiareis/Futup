"""
Dados de exemplo do Futup.

TODO back-end: este arquivo é apagado quando todas as funções de core/services.py
usarem os models (core/models.py).
Os dados vivem só na memória do servidor: o que for criado ou alterado pelas
telas volta ao estado inicial quando o servidor reinicia.

Formato (espelha docs/modelagem/banco-de-dados/Modelo_de_Dados_Futup.pdf):
- USUARIOS:  id, nome, email, cidade
- QUADRAS:   id, nome, endereco, cidade, lat, lon, modalidade, cadastrada_por
- PELADAS:   id, titulo, modalidade, inicio, duracao_min, quadra_id, organizador_id,
             distribuicao ("sorteio" | "livre"), max_times, status ("aberta" | "cancelada"),
             participantes [{usuario_id, time}], times ["A", ...], fila ["A", ...],
             partidas [{ordem, a, b, gols_a, gols_b, vencedor, subs}],
             substituicoes [{sai_id, entra_id}], previsao [{hora, prob, mm}] | None,
             sugestoes ["15:00", ...]
"""

from datetime import datetime

# Usuário "logado" na demonstração.
# TODO back-end: vem de request.user depois do login real.
USUARIO_DEMO_ID = 1

_NOMES = [
    "Pedro Maia", "João Maia", "Pedro Barbosa", "Lucas Andrade", "Rafael Costa",
    "Bruno Lima", "Gabriel Souza", "Matheus Rocha", "Thiago Alves", "Felipe Nunes",
    "Diego Martins", "André Ribeiro", "Caio Ferreira", "Vitor Gomes", "Igor Santos",
    "Leandro Pires", "Marcelo Dias", "Rodrigo Teixeira", "Gustavo Moraes", "Daniel Freitas",
    "Henrique Lopes", "Paulo Cardoso", "Renato Araújo", "Samuel Barros", "Otávio Mendes",
    "Eduardo Pinto", "Fábio Correia", "Murilo Campos", "Leonardo Vieira", "Arthur Castro",
    "Ana Clara", "Beatriz Melo", "Carla Duarte", "Juliana Reis", "Larissa Prado",
    "Mariana Fonseca", "Natália Rezende", "Patrícia Moura", "Camila Torres", "Fernanda Lins",
    "Ricardo Neves", "Alex Siqueira", "Wesley Ramos", "Hugo Batista", "Davi Monteiro",
    "Breno Cunha", "Enzo Farias", "Kauã Brito", "Nicolas Paiva", "Yuri Tavares",
    "Sérgio Bastos", "Valter Matos", "Wagner Aguiar", "Zeca Moreira", "Julio Peixoto",
    "Ivan Sales", "Heitor Valente", "Gil Damasceno", "Fred Antunes", "Edu Carvalho",
]

_CIDADES = ["Brasília", "Taguatinga", "Águas Claras"]

USUARIOS = [
    {
        "id": i + 1,
        "nome": nome,
        "email": nome.lower().replace(" ", ".").replace("á", "a").replace("ú", "u")
                 .replace("é", "e").replace("í", "i").replace("ó", "o").replace("ç", "c")
                 .replace("â", "a").replace("ã", "a") + "@email.com",
        "cidade": _CIDADES[i % 3],
    }
    for i, nome in enumerate(_NOMES)
]

QUADRAS = [
    {"id": 1, "nome": "Quadra Central", "endereco": "SQN 208, Bloco A", "cidade": "Brasília",
     "lat": -15.7801, "lon": -47.8829, "modalidade": "futsal", "cadastrada_por": 1},
    {"id": 2, "nome": "Arena Society Norte", "endereco": "SGAN 910, Conjunto B", "cidade": "Brasília",
     "lat": -15.7562, "lon": -47.8851, "modalidade": "sintetico", "cadastrada_por": 2},
    {"id": 3, "nome": "Campo do Parque", "endereco": "Parque da Cidade, Estacionamento 9", "cidade": "Brasília",
     "lat": -15.8016, "lon": -47.9065, "modalidade": "campo", "cadastrada_por": 3},
    {"id": 4, "nome": "Areia do Lago", "endereco": "SCES Trecho 2", "cidade": "Brasília",
     "lat": -15.8155, "lon": -47.8672, "modalidade": "futevolei", "cadastrada_por": 1},
    {"id": 5, "nome": "Ginásio Taguatinga", "endereco": "QNB 12, Área Especial", "cidade": "Taguatinga",
     "lat": -15.8320, "lon": -48.0570, "modalidade": "futsal", "cadastrada_por": 4},
    {"id": 6, "nome": "Society Águas Claras", "endereco": "Rua 12 Norte, Lote 4", "cidade": "Águas Claras",
     "lat": -15.8366, "lon": -48.0263, "modalidade": "sintetico", "cadastrada_por": 5},
]


def _participantes(ids_por_time, sem_time=()):
    """Monta a lista de participantes a partir de {"A": [ids], ...}."""
    lista = []
    for time, ids in ids_por_time.items():
        lista += [{"usuario_id": uid, "time": time} for uid in ids]
    lista += [{"usuario_id": uid, "time": None} for uid in sem_time]
    return lista


PELADAS = [
    {   # Organizada pelo usuário demo; fila já com uma partida jogada. Clima: sem chuva.
        "id": 1, "titulo": "Pelada de sábado", "modalidade": "futsal",
        "inicio": datetime(2026, 12, 12, 16, 0), "duracao_min": 90,
        "quadra_id": 1, "organizador_id": 1, "distribuicao": "sorteio", "max_times": 5,
        "status": "aberta",
        "participantes": _participantes(
            {"A": [1, 4, 5, 6, 7], "B": [8, 9, 10, 11, 12], "C": [13, 14, 15, 16, 17], "D": [18, 19, 20]},
            sem_time=[21, 22],
        ),
        "times": ["A", "B", "C", "D"],
        "fila": ["A", "C", "D", "B"],
        "partidas": [{"ordem": 1, "a": "A", "b": "B", "gols_a": 3, "gols_b": 2, "vencedor": "A", "subs": []}],
        "substituicoes": [],
        "previsao": [{"hora": "16:00", "prob": 5, "mm": 0.0}, {"hora": "17:00", "prob": 10, "mm": 0.0}],
        "sugestoes": [],
    },
    {   # Cheia; usuário demo participa. Clima: alerta (30%).
        "id": 2, "titulo": "Racha da quinta", "modalidade": "sintetico",
        "inicio": datetime(2026, 12, 17, 19, 30), "duracao_min": 90,
        "quadra_id": 2, "organizador_id": 2, "distribuicao": "livre", "max_times": 5,
        "status": "aberta",
        "participantes": _participantes({
            "A": [2, 1, 23, 24, 25, 26, 27], "B": [28, 29, 30, 31, 32, 33, 34],
            "C": [35, 36, 37, 38, 39, 40, 41], "D": [42, 43, 44, 45, 46, 47, 48],
            "E": [49, 50, 51, 52, 53, 54, 55],
        }),
        "times": ["A", "B", "C", "D", "E"],
        "fila": ["A", "B", "C", "D", "E"],
        "partidas": [], "substituicoes": [],
        "previsao": [{"hora": "19:00", "prob": 15, "mm": 0.2}, {"hora": "20:00", "prob": 30, "mm": 0.8},
                     {"hora": "21:00", "prob": 20, "mm": 0.4}],
        "sugestoes": [],
    },
    {   # Clima: sugestão de remarcar (65%).
        "id": 3, "titulo": "Futebol de domingo", "modalidade": "campo",
        "inicio": datetime(2026, 12, 13, 9, 0), "duracao_min": 120,
        "quadra_id": 3, "organizador_id": 3, "distribuicao": "sorteio", "max_times": 4,
        "status": "aberta",
        "participantes": _participantes(
            {"A": [3, 1, 4, 5, 6, 7, 8, 9, 10, 11, 12], "B": [13, 14, 15, 16, 17, 18, 19, 20]},
            sem_time=[21, 22, 23],
        ),
        "times": ["A", "B"],
        "fila": ["A", "B"],
        "partidas": [], "substituicoes": [],
        "previsao": [{"hora": "09:00", "prob": 45, "mm": 1.5}, {"hora": "10:00", "prob": 65, "mm": 4.0}],
        "sugestoes": ["07:00 (mesmo dia)", "12:00 (mesmo dia)"],
    },
    {   # Clima: sem previsão definida (API sem dados para a data).
        "id": 4, "titulo": "Futevôlei na orla", "modalidade": "futevolei",
        "inicio": datetime(2026, 12, 30, 7, 30), "duracao_min": 60,
        "quadra_id": 4, "organizador_id": 1, "distribuicao": "livre", "max_times": 7,
        "status": "aberta",
        "participantes": _participantes({"A": [1, 30], "B": [31, 32], "C": [33]}),
        "times": ["A", "B", "C"],
        "fila": ["A", "B", "C"],
        "partidas": [], "substituicoes": [],
        "previsao": None,
        "sugestoes": [],
    },
    {   # Clima: remarcar por chuva forte (42% e 9 mm/h).
        "id": 5, "titulo": "Futsal da galera", "modalidade": "futsal",
        "inicio": datetime(2026, 12, 15, 20, 0), "duracao_min": 60,
        "quadra_id": 5, "organizador_id": 4, "distribuicao": "sorteio", "max_times": 4,
        "status": "aberta",
        "participantes": _participantes({"A": [4, 5, 6, 7, 8], "B": [9, 10, 11]}),
        "times": ["A", "B"],
        "fila": ["A", "B"],
        "partidas": [], "substituicoes": [],
        "previsao": [{"hora": "20:00", "prob": 42, "mm": 9.1}],
        "sugestoes": ["19:00 (mesmo dia)", "22:00 (mesmo dia)"],
    },
    {   # Sem chuva, outra cidade, com vagas.
        "id": 6, "titulo": "Society de Águas Claras", "modalidade": "sintetico",
        "inicio": datetime(2026, 12, 19, 10, 0), "duracao_min": 90,
        "quadra_id": 6, "organizador_id": 5, "distribuicao": "livre", "max_times": 3,
        "status": "aberta",
        "participantes": _participantes({"A": [5, 12, 13, 14], "B": [15, 16]}),
        "times": ["A", "B"],
        "fila": ["A", "B"],
        "partidas": [], "substituicoes": [],
        "previsao": [{"hora": "10:00", "prob": 0, "mm": 0.0}, {"hora": "11:00", "prob": 5, "mm": 0.0}],
        "sugestoes": [],
    },
    {   # Cancelada.
        "id": 7, "titulo": "Futsal de terça (cancelada)", "modalidade": "futsal",
        "inicio": datetime(2026, 12, 16, 18, 0), "duracao_min": 60,
        "quadra_id": 1, "organizador_id": 6, "distribuicao": "sorteio", "max_times": 3,
        "status": "cancelada",
        "participantes": _participantes({"A": [6, 1, 7]}),
        "times": ["A"],
        "fila": ["A"],
        "partidas": [], "substituicoes": [],
        "previsao": None,
        "sugestoes": [],
    },
]
