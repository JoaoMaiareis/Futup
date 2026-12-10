"""
Views do front do Futup. Só montam a tela: toda leitura/alteração de dados
passa por core/services.py (hoje com mock; depois com o back-end real).
"""

from datetime import datetime
from functools import wraps

from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from core import regras, services
from .forms import (CadastroForm, LoginForm, PeladaForm, PerfilForm,
                    QuadraForm, ResultadoForm)


# ---------------------------------------------------------------- utilidades

def login_obrigatorio(view):
    """TODO back-end: trocar por django.contrib.auth.decorators.login_required."""
    @wraps(view)
    def _wrapped(request, *args, **kwargs):
        if not request.session.get("usuario_id"):
            messages.info(request, "Entre na sua conta para continuar.")
            return redirect(f"/entrar/?proximo={request.path}")
        return view(request, *args, **kwargs)
    return _wrapped


def _uid(request):
    return request.session.get("usuario_id")


def _pelada_ou_404(pelada_id, usuario_id):
    try:
        return services.obter_pelada(pelada_id, usuario_id)
    except services.ErroNegocio:
        raise Http404("Pelada não encontrada")


def _executar(request, funcao, *args, sucesso=None):
    """Roda uma ação do services e transforma erros de regra em mensagens."""
    try:
        resultado = funcao(*args)
    except (services.ErroNegocio, services.ErroPermissao) as erro:
        messages.error(request, str(erro))
        return None
    if sucesso:
        messages.success(request, sucesso)
    return resultado if resultado is not None else True


def _modalidades_json():
    return {k: {"nome": v["nome"], "por_time": v["por_time"], "max_times": v["max_times"]}
            for k, v in regras.MODALIDADES.items()}


# ---------------------------------------------------------------- autenticação

def login(request):
    if _uid(request):
        return redirect("web:visao_geral")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        usuario = _executar(request, services.autenticar, form.cleaned_data["email"], form.cleaned_data["senha"])
        if usuario:
            request.session["usuario_id"] = usuario["id"]
            messages.success(request, f"Bem-vindo, {usuario['nome'].split()[0]}!")
            proximo = request.GET.get("proximo", "")
            return redirect(proximo if proximo.startswith("/") and not proximo.startswith("//") else "web:visao_geral")
    return render(request, "web/login.html", {"form": form})


def cadastro(request):
    form = CadastroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        c = form.cleaned_data
        usuario = _executar(request, services.cadastrar_usuario, c["nome"], c["email"], c["senha"], c["cidade"])
        if usuario:
            request.session["usuario_id"] = usuario["id"]
            messages.success(request, "Conta criada! Agora é só achar uma pelada.")
            return redirect("web:visao_geral")
    return render(request, "web/cadastro.html", {"form": form})


@require_POST
def sair(request):
    # TODO back-end: django.contrib.auth.logout(request)
    request.session.flush()
    messages.info(request, "Você saiu da sua conta.")
    return redirect("web:login")


# ---------------------------------------------------------------- visão geral

@login_obrigatorio
def visao_geral(request):
    uid = _uid(request)
    minhas = services.minhas_peladas(uid)
    proximas = sorted([p for p in minhas["organizo"] + minhas["jogo"] if p["situacao"] != "cancelada"],
                      key=lambda p: p["inicio"])
    com_vagas = [p for p in services.listar_peladas(uid, so_com_vagas=True) if not p["participo"]][:3]
    alertas = [p for p in proximas if p["clima"]["estado"] in (regras.ALERTA, regras.REMARCAR)]
    return render(request, "web/visao_geral.html", {
        "proximas": proximas, "com_vagas": com_vagas, "alertas": alertas,
        "total_organizo": len(minhas["organizo"]), "total_jogo": len(minhas["jogo"]),
    })


# ---------------------------------------------------------------- peladas

def encontrar_peladas(request):
    g = request.GET
    filtros = {"busca": g.get("busca", "").strip(), "modalidade": g.get("modalidade", ""),
               "cidade": g.get("cidade", ""), "data": g.get("data", ""),
               "so_com_vagas": g.get("so_com_vagas") == "1"}
    peladas = services.listar_peladas(_uid(request), **filtros)
    return render(request, "web/encontrar_peladas.html", {
        "peladas": peladas, "filtros": filtros, "modalidades": regras.MODALIDADES,
        "cidades": services.cidades(), "filtrando": any(filtros.values()),
    })


@login_obrigatorio
def criar_pelada(request):
    form = PeladaForm(request.POST or None, initial={"modalidade": request.GET.get("modalidade", "futsal")})
    if request.method == "POST" and form.is_valid():
        c = form.cleaned_data
        dados = {**c, "inicio": datetime.combine(c["data"], c["hora"])}
        pelada = _executar(request, services.criar_pelada, dados, _uid(request), sucesso="Pelada criada!")
        if pelada:
            return redirect("web:detalhes_pelada", pelada_id=pelada["id"])
    quadras = services.listar_quadras()
    return render(request, "web/criar_pelada.html", {
        "form": form, "modalidades_json": _modalidades_json(),
        "quadras_mod": {q["id"]: q["modalidade"] for q in quadras},
    })


def detalhes_pelada(request, pelada_id):
    pelada = _pelada_ou_404(pelada_id, _uid(request))
    return render(request, "web/detalhes_pelada.html", {"p": pelada})


@require_POST
@login_obrigatorio
def entrar_pelada(request, pelada_id):
    _executar(request, services.entrar_na_pelada, pelada_id, _uid(request), request.POST.get("time") or None,
              sucesso="Participação confirmada!")
    return redirect("web:detalhes_pelada", pelada_id=pelada_id)


@require_POST
@login_obrigatorio
def sair_pelada(request, pelada_id):
    _executar(request, services.sair_da_pelada, pelada_id, _uid(request), sucesso="Você saiu da pelada.")
    return redirect("web:detalhes_pelada", pelada_id=pelada_id)


@require_POST
@login_obrigatorio
def remover_participante(request, pelada_id, usuario_id):
    _executar(request, services.remover_participante, pelada_id, _uid(request), usuario_id,
              sucesso="Participante removido.")
    return redirect(request.POST.get("voltar") or f"/peladas/{pelada_id}/")


@require_POST
@login_obrigatorio
def cancelar_pelada(request, pelada_id):
    _executar(request, services.cancelar_pelada, pelada_id, _uid(request), sucesso="Pelada cancelada.")
    return redirect("web:detalhes_pelada", pelada_id=pelada_id)


@login_obrigatorio
def minhas_peladas(request):
    return render(request, "web/minhas_peladas.html", services.minhas_peladas(_uid(request)))


# ---------------------------------------------------------------- times

@login_obrigatorio
def gerenciar_times(request, pelada_id):
    uid = _uid(request)
    pelada = _pelada_ou_404(pelada_id, uid)
    if request.method == "POST":
        acao = request.POST.get("acao")
        if acao == "criar_time":
            letra = _executar(request, services.criar_time, pelada_id, uid)
            if letra:
                messages.success(request, f"Time {letra} criado e colocado no fim da fila.")
        elif acao == "sortear":
            n = _executar(request, services.sortear_times, pelada_id, uid)
            if n:
                messages.success(request, f"Sorteio feito para {n} jogador(es) sem time.")
        elif acao == "mover":
            _executar(request, services.mover_jogador, pelada_id, uid, int(request.POST["usuario_id"]),
                      request.POST.get("time", ""), sucesso="Jogador movido.")
        return redirect("web:gerenciar_times", pelada_id=pelada_id)
    return render(request, "web/gerenciar_times.html", {"p": pelada})


# ---------------------------------------------------------------- fila e resultados

@login_obrigatorio
def fila_resultados(request, pelada_id):
    uid = _uid(request)
    _pelada_ou_404(pelada_id, uid)
    if request.method == "POST":
        acao = request.POST.get("acao")
        if acao == "resultado":
            form = ResultadoForm(request.POST)
            if form.is_valid():
                r = _executar(request, services.registrar_resultado, pelada_id, uid,
                              form.cleaned_data["gols_a"], form.cleaned_data["gols_b"])
                if r:
                    if r["vencedor"]:
                        perdedor = r["b"] if r["vencedor"] == r["a"] else r["a"]
                        msg = f"Time {r['vencedor']} venceu e continua; time {perdedor} foi para o fim da fila."
                    else:
                        msg = f"Empate: times {r['a']} e {r['b']} foram para o fim da fila, em ordem alfabética."
                    if r["teve_subs"]:
                        msg += " Quem entrou de reposição voltou ao time original."
                    messages.success(request, msg)
            else:
                messages.error(request, "Informe os gols dos dois times (números de 0 a 99).")
        elif acao == "substituir":
            try:
                sai, entra = int(request.POST["sai_id"]), int(request.POST["entra_id"])
            except (KeyError, ValueError):
                messages.error(request, "Escolha quem sai e quem entra.")
            else:
                _executar(request, services.registrar_substituicao, pelada_id, uid, sai, entra,
                          sucesso="Reposição registrada até o fim da partida.")
        return redirect("web:fila_resultados", pelada_id=pelada_id)
    return render(request, "web/fila_resultados.html", services.estado_da_fila(pelada_id, uid))


# ---------------------------------------------------------------- quadras

def quadras(request):
    g = request.GET
    filtros = {"modalidade": g.get("modalidade", ""), "cidade": g.get("cidade", ""),
               "busca": g.get("busca", "").strip()}
    return render(request, "web/quadras.html", {
        "quadras": services.listar_quadras(**filtros), "filtros": filtros,
        "modalidades": regras.MODALIDADES, "cidades": services.cidades(),
    })


@login_obrigatorio
def cadastrar_quadra(request):
    form = QuadraForm(request.POST or None)
    duplicada = None
    if request.method == "POST" and form.is_valid():
        duplicada = services.verificar_quadra_duplicada(form.cleaned_data)
        if not duplicada:
            q = _executar(request, services.cadastrar_quadra, form.cleaned_data, _uid(request),
                          sucesso="Quadra cadastrada!")
            if q:
                return redirect(f"/quadras/#quadra-{q['id']}")
    return render(request, "web/cadastrar_quadra.html", {
        "form": form, "duplicada": duplicada, "distancia": regras.DISTANCIA_DUPLICADA_M,
    })


# ---------------------------------------------------------------- perfil

@login_obrigatorio
def perfil(request):
    uid = _uid(request)
    usuario = services.obter_usuario(uid)
    form = PerfilForm(request.POST or None, initial={"nome": usuario["nome"], "cidade": usuario["cidade"]})
    if request.method == "POST" and form.is_valid():
        services.atualizar_perfil(uid, form.cleaned_data["nome"], form.cleaned_data["cidade"])
        messages.success(request, "Perfil atualizado.")
        return redirect("web:perfil")
    return render(request, "web/perfil.html", {
        "form": form, "stats": services.estatisticas_usuario(uid),
        "minhas_quadras": [q for q in services.listar_quadras() if q["cadastrada_por"] == uid],
    })
