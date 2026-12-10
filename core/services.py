"""
Camada de serviços: é a ÚNICA porta entre o front (app web), a API (core/api)
e os dados. As telas e a API chamam estas funções; ninguém lê dados direto.

Hoje cada função lê e altera os dados de exemplo de core/mock.py (na memória).
TODO back-end: trocar o corpo de cada função por consultas aos models
(core/models.py), devolvendo dicionários com as MESMAS chaves — assim as telas
continuam funcionando sem mudar nenhum template. Passo a passo em
docs/tarefas-backend.md.

Erros de regra viram ErroNegocio (status 400/404/409) e ErroPermissao (403).
"""

import random
from datetime import datetime, timedelta

from . import mock, regras


class ErroNegocio(Exception):
    """Violação de regra. `status` é o código HTTP que a API deve devolver."""

    def __init__(self, mensagem, status=400):
        super().__init__(mensagem)
        self.status = status


class ErroPermissao(Exception):
    """Usuário sem permissão (não é o organizador...). API: 403."""


# ====================================================================== usuários

def obter_usuario(usuario_id):
    # TODO back-end: User.objects.filter(id=usuario_id).first()
    return next((u for u in mock.USUARIOS if u["id"] == usuario_id), None)


def autenticar(email, senha):
    """
    TODO back-end: login real (django.contrib.auth.authenticate + login) —
    POST /api/v1/auth/login/. Hoje qualquer senha entra: se o e-mail existir no
    mock entra como esse usuário, senão entra como o usuário de demonstração.
    """
    if not email or not senha:
        raise ErroNegocio("Informe e-mail e senha.")
    usuario = next((u for u in mock.USUARIOS if u["email"] == email.strip().lower()), None)
    return usuario or obter_usuario(mock.USUARIO_DEMO_ID)


def cadastrar_usuario(nome, email, senha, cidade):
    """TODO back-end: criar User com senha em hash — POST /api/v1/usuarios/."""
    email = email.strip().lower()
    if any(u["email"] == email for u in mock.USUARIOS):
        raise ErroNegocio("Já existe uma conta com esse e-mail.", status=409)
    usuario = {"id": max(u["id"] for u in mock.USUARIOS) + 1, "nome": nome.strip(),
               "email": email, "cidade": cidade.strip()}
    mock.USUARIOS.append(usuario)  # a senha não é guardada no mock
    return usuario


def atualizar_perfil(usuario_id, nome, cidade):
    """TODO back-end: PATCH /api/v1/usuarios/me/ (endpoint a incluir no contrato)."""
    usuario = obter_usuario(usuario_id)
    usuario["nome"], usuario["cidade"] = nome.strip(), cidade.strip()
    return usuario


def estatisticas_usuario(usuario_id):
    """Números do perfil. TODO back-end: agregações com o ORM."""
    organizo = [p for p in mock.PELADAS if p["organizador_id"] == usuario_id]
    jogo = [p for p in mock.PELADAS if any(x["usuario_id"] == usuario_id for x in p["participantes"])]
    quadras = [q for q in mock.QUADRAS if q["cadastrada_por"] == usuario_id]
    return {"organizo": len(organizo), "jogo": len(jogo), "quadras": len(quadras)}


# ====================================================================== quadras

def obter_quadra(quadra_id):
    # TODO back-end: Quadra.objects.filter(id=quadra_id).first() — GET /api/v1/quadras/{id}/
    q = next((q for q in mock.QUADRAS if q["id"] == quadra_id), None)
    return _detalhar_quadra(q) if q else None


def _detalhar_quadra(q):
    return {**q, "modalidade_nome": regras.MODALIDADES[q["modalidade"]]["nome"],
            "cadastrada_por_nome": (obter_usuario(q["cadastrada_por"]) or {}).get("nome", "—")}


def listar_quadras(modalidade="", cidade="", busca=""):
    """TODO back-end: GET /api/v1/quadras/ com filtros."""
    quadras = mock.QUADRAS
    if modalidade:
        quadras = [q for q in quadras if q["modalidade"] == modalidade]
    if cidade:
        quadras = [q for q in quadras if q["cidade"] == cidade]
    if busca:
        b = busca.lower()
        quadras = [q for q in quadras if b in q["nome"].lower() or b in q["endereco"].lower()]
    return [_detalhar_quadra(q) for q in quadras]


def cidades():
    return sorted({q["cidade"] for q in mock.QUADRAS})


def verificar_quadra_duplicada(dados):
    """Devolve a quadra já cadastrada igual a esta, ou None (regra em regras.quadra_duplicada)."""
    dup = regras.quadra_duplicada(dados, mock.QUADRAS)
    return _detalhar_quadra(dup) if dup else None


def cadastrar_quadra(dados, usuario_id):
    """TODO back-end: POST /api/v1/quadras/ — validar duplicidade também no servidor."""
    if verificar_quadra_duplicada(dados):
        raise ErroNegocio("Essa quadra já está cadastrada.", status=409)
    quadra = {"id": max(q["id"] for q in mock.QUADRAS) + 1, **dados, "cadastrada_por": usuario_id}
    mock.QUADRAS.append(quadra)
    return _detalhar_quadra(quadra)


# ====================================================================== clima

def clima_da_pelada(pelada):
    """
    TODO back-end: consultar a Open-Meteo (GET /api/v1/peladas/{id}/clima/) com as
    coordenadas da quadra e as horas que a pelada toca; em erro/timeout da API,
    devolver horas=None para cair em "sem previsão definida".
    Hoje usa a previsão fixa do mock.
    """
    horas = pelada.get("previsao")
    avaliacao = regras.avaliar_clima(horas)
    for h in horas or []:
        h["intensidade"] = regras.intensidade(h["mm"]) if h["mm"] > 0 else "—"
    sugestoes = pelada.get("sugestoes", []) if avaliacao["estado"] == regras.REMARCAR else []
    # TODO back-end: sugestões reais (GET /api/v1/peladas/{id}/sugestoes-reagendamento/),
    # no mesmo dia, 1 hora antes ou depois da chuva.
    return {**avaliacao, "horas": horas, "sugestoes": sugestoes}


# ====================================================================== peladas

def _bruta(pelada_id):
    p = next((p for p in mock.PELADAS if p["id"] == pelada_id), None)
    if p is None:
        raise ErroNegocio("Pelada não encontrada.", status=404)
    return p


def _exigir_organizador(p, usuario_id):
    if p["organizador_id"] != usuario_id:
        raise ErroPermissao("Só o organizador pode fazer isso.")


def _exigir_aberta(p):
    if p["status"] == "cancelada":
        raise ErroNegocio("Esta pelada foi cancelada.", status=409)


def _detalhar(p, usuario_id=None):
    """Junta na pelada tudo que as telas precisam (quadra, vagas, times, clima...)."""
    mod = regras.MODALIDADES[p["modalidade"]]
    cap = regras.capacidade(p["modalidade"], p["max_times"])
    ocupadas = len(p["participantes"])
    cheia = ocupadas >= cap
    if p["status"] == "cancelada":
        situacao = "cancelada"
    elif cheia:
        situacao = "cheia"
    else:
        situacao = "aberta"

    times = []
    for letra in p["times"]:
        jogadores = [obter_usuario(x["usuario_id"]) for x in p["participantes"] if x["time"] == letra]
        times.append({"letra": letra, "jogadores": jogadores, "vagas": mod["por_time"] - len(jogadores),
                      "posicao": p["fila"].index(letra) + 1 if letra in p["fila"] else None})
    sem_time = [obter_usuario(x["usuario_id"]) for x in p["participantes"] if x["time"] is None]
    meu = next((x for x in p["participantes"] if x["usuario_id"] == usuario_id), None)

    return {
        **p,
        "modalidade_nome": mod["nome"],
        "por_time": mod["por_time"],
        "limite_times": mod["max_times"],
        "quadra": obter_quadra(p["quadra_id"]),
        "organizador": obter_usuario(p["organizador_id"]),
        "fim": p["inicio"] + timedelta(minutes=p["duracao_min"]),
        "capacidade": cap,
        "ocupadas": ocupadas,
        "vagas": max(cap - ocupadas, 0),
        "percentual": round(100 * ocupadas / cap) if cap else 0,
        "minimo_ideal": regras.minimo_ideal(p["modalidade"]),
        "cheia": cheia,
        "situacao": situacao,
        "times_detalhe": times,
        "times_com_vaga": [t for t in times if t["vagas"] > 0],
        "sem_time": sem_time,
        "clima": clima_da_pelada(p),
        "sou_organizador": usuario_id is not None and p["organizador_id"] == usuario_id,
        "participo": meu is not None,
        "meu_time": meu["time"] if meu else None,
        "pode_criar_time": len(p["times"]) < p["max_times"],
    }


def obter_pelada(pelada_id, usuario_id=None):
    """TODO back-end: GET /api/v1/peladas/{id}/"""
    return _detalhar(_bruta(pelada_id), usuario_id)


def listar_peladas(usuario_id=None, busca="", modalidade="", cidade="", data="",
                   so_com_vagas=False, incluir_canceladas=False):
    """TODO back-end: GET /api/v1/peladas/ com filtros (query string)."""
    resultado = []
    for p in sorted(mock.PELADAS, key=lambda p: p["inicio"]):
        d = _detalhar(p, usuario_id)
        if not incluir_canceladas and d["situacao"] == "cancelada":
            continue
        if modalidade and p["modalidade"] != modalidade:
            continue
        if cidade and d["quadra"]["cidade"] != cidade:
            continue
        if data and p["inicio"].date().isoformat() != data:
            continue
        if so_com_vagas and d["cheia"]:
            continue
        if busca and busca.lower() not in (p["titulo"] + " " + d["quadra"]["nome"]).lower():
            continue
        resultado.append(d)
    return resultado


def minhas_peladas(usuario_id):
    """Separa as peladas que o usuário organiza e as que ele joga."""
    todas = listar_peladas(usuario_id, incluir_canceladas=True)
    return {
        "organizo": [p for p in todas if p["sou_organizador"]],
        "jogo": [p for p in todas if p["participo"] and not p["sou_organizador"]],
    }


def criar_pelada(dados, organizador_id):
    """
    TODO back-end: POST /api/v1/peladas/. Validações abaixo também precisam
    existir no servidor (modalidade x quadra, limite de times, data futura).
    """
    mod = regras.MODALIDADES.get(dados["modalidade"])
    if mod is None:
        raise ErroNegocio("Modalidade inválida.")
    quadra = obter_quadra(dados["quadra_id"])
    if quadra is None or quadra["modalidade"] != dados["modalidade"]:
        raise ErroNegocio("Escolha uma quadra da mesma modalidade da pelada.")
    if not 1 <= dados["max_times"] <= mod["max_times"]:
        raise ErroNegocio(f"{mod['nome']} aceita de 1 a {mod['max_times']} times.")
    if dados["inicio"] <= datetime.now():
        raise ErroNegocio("A pelada precisa ser numa data futura.")

    times = list(regras.LETRAS[:min(2, dados["max_times"])])
    pelada = {
        "id": max(p["id"] for p in mock.PELADAS) + 1,
        "titulo": dados["titulo"], "modalidade": dados["modalidade"], "inicio": dados["inicio"],
        "duracao_min": dados["duracao_min"], "quadra_id": dados["quadra_id"],
        "organizador_id": organizador_id, "distribuicao": dados["distribuicao"],
        "max_times": dados["max_times"], "status": "aberta",
        "participantes": [], "times": times, "fila": list(times),
        "partidas": [], "substituicoes": [],
        "previsao": None,  # TODO back-end: vem da Open-Meteo
        "sugestoes": [],
    }
    if dados.get("vou_jogar"):
        pelada["participantes"].append({"usuario_id": organizador_id, "time": None})
    mock.PELADAS.append(pelada)
    return pelada


def entrar_na_pelada(pelada_id, usuario_id, time=None):
    """
    TODO back-end: POST /api/v1/peladas/{id}/participantes/ — checar vaga com
    transação (dois usuários na última vaga). Pelada cheia = 409.
    Times "sorteio": entra sem time e o organizador sorteia.
    Times "livre": pode escolher um time com vaga (decisão ainda pendente no grupo).
    """
    p = _bruta(pelada_id)
    _exigir_aberta(p)
    d = _detalhar(p, usuario_id)
    if d["participo"]:
        raise ErroNegocio("Você já está nesta pelada.", status=409)
    if d["cheia"]:
        raise ErroNegocio("Pelada cheia: não há mais vagas.", status=409)
    if time:
        if p["distribuicao"] != "livre":
            raise ErroNegocio("Nesta pelada os times são sorteados pelo organizador.")
        alvo = next((t for t in d["times_detalhe"] if t["letra"] == time), None)
        if alvo is None or alvo["vagas"] <= 0:
            raise ErroNegocio(f"O time {time} não tem vaga.")
    p["participantes"].append({"usuario_id": usuario_id, "time": time or None})


def sair_da_pelada(pelada_id, usuario_id):
    """TODO back-end: DELETE /api/v1/peladas/{id}/participantes/me/"""
    p = _bruta(pelada_id)
    _remover(p, usuario_id)


def remover_participante(pelada_id, organizador_id, usuario_id):
    """TODO back-end: endpoint de remoção pelo organizador (a incluir no contrato)."""
    p = _bruta(pelada_id)
    _exigir_organizador(p, organizador_id)
    _remover(p, usuario_id)


def _remover(p, usuario_id):
    antes = len(p["participantes"])
    p["participantes"] = [x for x in p["participantes"] if x["usuario_id"] != usuario_id]
    if len(p["participantes"]) == antes:
        raise ErroNegocio("Essa pessoa não está na pelada.")
    p["substituicoes"] = [s for s in p["substituicoes"]
                          if usuario_id not in (s["sai_id"], s["entra_id"])]


def cancelar_pelada(pelada_id, usuario_id):
    """TODO back-end: POST /api/v1/peladas/{id}/cancelar/ (só organizador)."""
    p = _bruta(pelada_id)
    _exigir_organizador(p, usuario_id)
    _exigir_aberta(p)
    p["status"] = "cancelada"


# ====================================================================== times

def criar_time(pelada_id, usuario_id):
    """TODO back-end: POST /api/v1/peladas/{id}/times/ — letra seguinte e entra no fim da fila."""
    p = _bruta(pelada_id)
    _exigir_organizador(p, usuario_id)
    _exigir_aberta(p)
    if len(p["times"]) >= p["max_times"]:
        raise ErroNegocio("Limite de times desta pelada atingido.")
    letra = regras.LETRAS[len(p["times"])]
    p["times"].append(letra)
    p["fila"].append(letra)
    return letra


def sortear_times(pelada_id, usuario_id):
    """
    TODO back-end: POST /api/v1/peladas/{id}/times/sortear/.
    Distribui quem está sem time, aleatoriamente, só entre times com vaga;
    se todos lotarem e ainda couber time, cria o próximo.
    """
    p = _bruta(pelada_id)
    _exigir_organizador(p, usuario_id)
    _exigir_aberta(p)
    if p["distribuicao"] != "sorteio":
        raise ErroNegocio("Nesta pelada os times são livres: não há sorteio.")
    por_time = regras.MODALIDADES[p["modalidade"]]["por_time"]
    sem_time = [x for x in p["participantes"] if x["time"] is None]
    if not sem_time:
        raise ErroNegocio("Todo mundo já está em um time.")
    random.shuffle(sem_time)
    for x in sem_time:
        contagem = {t: sum(1 for y in p["participantes"] if y["time"] == t) for t in p["times"]}
        com_vaga = [t for t in p["times"] if contagem[t] < por_time]
        if not com_vaga and len(p["times"]) < p["max_times"]:
            com_vaga = [criar_time(pelada_id, usuario_id)]
        if not com_vaga:
            break
        x["time"] = random.choice(com_vaga)
    return len(sem_time)


def mover_jogador(pelada_id, organizador_id, usuario_id, time):
    """TODO back-end: PATCH /api/v1/times/{id}/participantes/{usuario_id}/. time "" = sem time."""
    p = _bruta(pelada_id)
    _exigir_organizador(p, organizador_id)
    _exigir_aberta(p)
    x = next((x for x in p["participantes"] if x["usuario_id"] == usuario_id), None)
    if x is None:
        raise ErroNegocio("Essa pessoa não está na pelada.")
    if time:
        if time not in p["times"]:
            raise ErroNegocio("Time inexistente.")
        por_time = regras.MODALIDADES[p["modalidade"]]["por_time"]
        if sum(1 for y in p["participantes"] if y["time"] == time) >= por_time and x["time"] != time:
            raise ErroNegocio(f"O time {time} já está completo.")
    x["time"] = time or None


# ====================================================================== fila e partidas

def estado_da_fila(pelada_id, usuario_id=None):
    """
    TODO back-end: GET /api/v1/peladas/{id}/fila/ e /partidas/.
    Devolve a partida em andamento (com as reposições aplicadas), quem espera
    e o histórico.
    """
    d = obter_pelada(pelada_id, usuario_id)
    fila = d["fila"]
    por_letra = {t["letra"]: t for t in d["times_detalhe"]}
    subs = d["substituicoes"]
    saiu = {s["sai_id"]: s for s in subs}

    def escalacao(letra):
        jogadores = []
        for j in por_letra[letra]["jogadores"]:
            if j["id"] in saiu:
                entra = obter_usuario(saiu[j["id"]]["entra_id"])
                entra_time = _time_de(d, entra["id"])
                jogadores.append({**entra, "substituto": True, "no_lugar_de": j["nome"], "time_original": entra_time})
            else:
                jogadores.append({**j, "substituto": False})
        return jogadores

    em_jogo = None
    if len(fila) >= 2:
        em_jogo = {"a": fila[0], "b": fila[1], "escalacao_a": escalacao(fila[0]),
                   "escalacao_b": escalacao(fila[1])}
    descansando = regras.times_descansando(fila)
    ja_entraram = {s["entra_id"] for s in subs}
    candidatos = [{**j, "time": t} for t in descansando for j in por_letra[t]["jogadores"]
                  if j["id"] not in ja_entraram]
    podem_sair = [] if em_jogo is None else [
        {**j, "time": t} for t in (fila[0], fila[1]) for j in por_letra[t]["jogadores"] if j["id"] not in saiu
    ]
    historico = [{**pt, "subs_detalhe": [{"sai": obter_usuario(s["sai_id"])["nome"],
                                          "entra": obter_usuario(s["entra_id"])["nome"]} for s in pt["subs"]]}
                 for pt in reversed(d["partidas"])]
    return {"pelada": d, "fila": [{"letra": t, "posicao": i + 1, "jogadores": len(por_letra[t]["jogadores"])}
                                  for i, t in enumerate(fila)],
            "em_jogo": em_jogo, "descansando": descansando, "candidatos": candidatos,
            "podem_sair": podem_sair,
            "substituicoes": [{"sai": obter_usuario(s["sai_id"]), "entra": obter_usuario(s["entra_id"])}
                              for s in subs],
            "historico": historico}


def _time_de(p, usuario_id):
    x = next((x for x in p["participantes"] if x["usuario_id"] == usuario_id), None)
    return x["time"] if x else None


def registrar_resultado(pelada_id, usuario_id, gols_a, gols_b):
    """
    TODO back-end: POST /api/v1/peladas/{id}/partidas/ + PATCH /api/v1/partidas/{id}/resultado/
    (em transação). A regra da fila está em regras.aplicar_resultado.
    Ao fim da partida, quem entrou de reposição volta ao time original.
    """
    p = _bruta(pelada_id)
    _exigir_organizador(p, usuario_id)
    _exigir_aberta(p)
    if len(p["fila"]) < 2:
        raise ErroNegocio("É preciso pelo menos 2 times para jogar.")
    a, b = p["fila"][0], p["fila"][1]
    try:
        nova_fila, vencedor = regras.aplicar_resultado(p["fila"], gols_a, gols_b)
    except ValueError as e:
        raise ErroNegocio(str(e)) from e
    p["partidas"].append({"ordem": len(p["partidas"]) + 1, "a": a, "b": b, "gols_a": gols_a,
                          "gols_b": gols_b, "vencedor": vencedor, "subs": list(p["substituicoes"])})
    p["fila"] = nova_fila
    teve_subs = bool(p["substituicoes"])
    p["substituicoes"] = []
    return {"a": a, "b": b, "vencedor": vencedor, "teve_subs": teve_subs}


def registrar_substituicao(pelada_id, usuario_id, sai_id, entra_id):
    """
    TODO back-end: endpoint de reposição (a incluir no contrato; decisão pendente
    sobre como registrar no resultado). Só entra quem está descansando (posição 3+).
    """
    p = _bruta(pelada_id)
    _exigir_organizador(p, usuario_id)
    _exigir_aberta(p)
    if len(p["fila"]) < 2:
        raise ErroNegocio("Não há partida em andamento.")
    time_sai, time_entra = _time_de(p, sai_id), _time_de(p, entra_id)
    if time_sai not in p["fila"][:2]:
        raise ErroNegocio("Quem sai precisa estar jogando a partida atual.")
    if not regras.pode_substituir(p["fila"], time_entra):
        raise ErroNegocio("Só pode entrar quem está descansando (time da posição 3 em diante).")
    if any(s["sai_id"] == sai_id for s in p["substituicoes"]):
        raise ErroNegocio("Essa pessoa já foi substituída nesta partida.")
    if any(s["entra_id"] == entra_id for s in p["substituicoes"]):
        raise ErroNegocio("Essa pessoa já entrou em outra reposição.")
    p["substituicoes"].append({"sai_id": sai_id, "entra_id": entra_id})
