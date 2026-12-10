from datetime import datetime

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render

from core import clima, regras
from core.models import MODALIDADES, Pelada, Quadra

from .forms import CadastroForm, LoginForm, PeladaForm, PerfilForm, QuadraForm


def previsao_da_pelada(pelada):
    if pelada.cancelada:
        return None
    quadra = pelada.quadra
    horas = clima.buscar_previsao(quadra.latitude, quadra.longitude, pelada.inicio, pelada.duracao_min)
    resultado = regras.avaliar_clima(horas)
    resultado["horas"] = horas
    return resultado


def cidades():
    lista = []
    for q in Quadra.objects.all():
        if q.cidade not in lista:
            lista.append(q.cidade)
    lista.sort()
    return lista


def entrar(request):
    if request.user.is_authenticated:
        return redirect("visao_geral")
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].lower()
        senha = form.cleaned_data["senha"]
        usuario = authenticate(request, username=email, password=senha)
        if usuario is None:
            messages.error(request, "E-mail ou senha incorretos.")
        else:
            login(request, usuario)
            messages.success(request, "Bem-vindo, " + usuario.first_name + "!")
            return redirect("visao_geral")
    return render(request, "web/login.html", {"form": form})


def cadastro(request):
    form = CadastroForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        usuario = User.objects.create_user(
            username=email,
            email=email,
            password=form.cleaned_data["senha"],
            first_name=form.cleaned_data["nome"],
        )
        login(request, usuario)
        messages.success(request, "Conta criada! Agora é só achar uma pelada.")
        return redirect("visao_geral")
    return render(request, "web/cadastro.html", {"form": form})


def sair(request):
    if request.method == "POST":
        logout(request)
        messages.info(request, "Você saiu da sua conta.")
    return redirect("login")


@login_required
def visao_geral(request):
    agora = datetime.now()
    minhas = Pelada.objects.filter(jogadores=request.user, cancelada=False, inicio__gte=agora)
    com_vagas = []
    for p in Pelada.objects.filter(cancelada=False, inicio__gte=agora).exclude(jogadores=request.user):
        if not p.esta_cheia() and len(com_vagas) < 3:
            com_vagas.append(p)
    return render(request, "web/visao_geral.html", {
        "minhas": minhas,
        "com_vagas": com_vagas,
        "total_organizo": Pelada.objects.filter(organizador=request.user).count(),
        "total_jogo": Pelada.objects.filter(jogadores=request.user).count(),
    })


def encontrar_peladas(request):
    busca = request.GET.get("busca", "")
    modalidade = request.GET.get("modalidade", "")
    cidade = request.GET.get("cidade", "")
    data = request.GET.get("data", "")
    so_com_vagas = request.GET.get("so_com_vagas") == "1"

    peladas = Pelada.objects.filter(cancelada=False, inicio__gte=datetime.now())
    if busca:
        peladas = peladas.filter(titulo__icontains=busca)
    if modalidade:
        peladas = peladas.filter(modalidade=modalidade)
    if cidade:
        peladas = peladas.filter(quadra__cidade=cidade)
    if data:
        peladas = peladas.filter(inicio__date=data)

    resultado = []
    for p in peladas:
        if so_com_vagas and p.esta_cheia():
            continue
        resultado.append(p)

    return render(request, "web/encontrar_peladas.html", {
        "peladas": resultado,
        "modalidades": MODALIDADES,
        "cidades": cidades(),
        "busca": busca,
        "modalidade": modalidade,
        "cidade": cidade,
        "data": data,
        "so_com_vagas": so_com_vagas,
    })


@login_required
def criar_pelada(request):
    form = PeladaForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        pelada = form.save(commit=False)
        pelada.organizador = request.user
        pelada.save()
        pelada.jogadores.add(request.user)
        messages.success(request, "Pelada criada!")
        return redirect("detalhes_pelada", pelada_id=pelada.id)
    return render(request, "web/criar_pelada.html", {"form": form})


def detalhes_pelada(request, pelada_id):
    pelada = get_object_or_404(Pelada, id=pelada_id)
    participo = request.user.is_authenticated and pelada.jogadores.filter(id=request.user.id).exists()
    return render(request, "web/detalhes_pelada.html", {
        "p": pelada,
        "jogadores": pelada.jogadores.all(),
        "participo": participo,
        "sou_organizador": pelada.organizador == request.user,
        "previsao": previsao_da_pelada(pelada),
    })


@login_required
def entrar_na_pelada(request, pelada_id):
    pelada = get_object_or_404(Pelada, id=pelada_id)
    if request.method == "POST":
        if pelada.cancelada:
            messages.error(request, "Esta pelada foi cancelada.")
        elif pelada.jogadores.filter(id=request.user.id).exists():
            messages.error(request, "Você já está nesta pelada.")
        elif pelada.esta_cheia():
            messages.error(request, "Pelada cheia: não há mais vagas.")
        else:
            pelada.jogadores.add(request.user)
            messages.success(request, "Participação confirmada!")
    return redirect("detalhes_pelada", pelada_id=pelada.id)


@login_required
def sair_da_pelada(request, pelada_id):
    pelada = get_object_or_404(Pelada, id=pelada_id)
    if request.method == "POST":
        pelada.jogadores.remove(request.user)
        messages.success(request, "Você saiu da pelada.")
    return redirect("detalhes_pelada", pelada_id=pelada.id)


@login_required
def cancelar_pelada(request, pelada_id):
    pelada = get_object_or_404(Pelada, id=pelada_id)
    if request.method == "POST":
        if pelada.organizador != request.user:
            messages.error(request, "Só o organizador pode cancelar a pelada.")
        else:
            pelada.cancelada = True
            pelada.save()
            messages.success(request, "Pelada cancelada.")
    return redirect("detalhes_pelada", pelada_id=pelada.id)


@login_required
def minhas_peladas(request):
    return render(request, "web/minhas_peladas.html", {
        "organizo": Pelada.objects.filter(organizador=request.user),
        "jogo": Pelada.objects.filter(jogadores=request.user).exclude(organizador=request.user),
    })


def quadras(request):
    modalidade = request.GET.get("modalidade", "")
    cidade = request.GET.get("cidade", "")
    lista = Quadra.objects.all()
    if modalidade:
        lista = lista.filter(modalidade=modalidade)
    if cidade:
        lista = lista.filter(cidade=cidade)
    return render(request, "web/quadras.html", {
        "quadras": lista,
        "modalidades": MODALIDADES,
        "cidades": cidades(),
        "modalidade": modalidade,
        "cidade": cidade,
    })


@login_required
def cadastrar_quadra(request):
    form = QuadraForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        quadra = form.save(commit=False)
        quadra.cadastrada_por = request.user
        quadra.save()
        messages.success(request, "Quadra cadastrada!")
        return redirect("quadras")
    return render(request, "web/cadastrar_quadra.html", {"form": form})


@login_required
def perfil(request):
    form = PerfilForm(request.POST or None, initial={"nome": request.user.first_name})
    if request.method == "POST" and form.is_valid():
        request.user.first_name = form.cleaned_data["nome"]
        request.user.save()
        messages.success(request, "Perfil atualizado.")
        return redirect("perfil")
    return render(request, "web/perfil.html", {
        "form": form,
        "total_organizo": Pelada.objects.filter(organizador=request.user).count(),
        "total_jogo": Pelada.objects.filter(jogadores=request.user).count(),
        "minhas_quadras": Quadra.objects.filter(cadastrada_por=request.user),
    })
