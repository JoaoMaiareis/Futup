from datetime import datetime

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from web.views import previsao_da_pelada

from .models import Pelada, Quadra


def quadra_para_json(q):
    return {
        "id": q.id,
        "nome": q.nome,
        "modalidade": q.modalidade,
        "endereco": q.endereco,
        "cidade": q.cidade,
        "latitude": q.latitude,
        "longitude": q.longitude,
    }


def pelada_para_json(p):
    return {
        "id": p.id,
        "titulo": p.titulo,
        "modalidade": p.modalidade,
        "inicio": p.inicio.strftime("%Y-%m-%dT%H:%M"),
        "duracao_min": p.duracao_min,
        "quadra": quadra_para_json(p.quadra),
        "organizador": p.organizador.first_name,
        "capacidade": p.capacidade(),
        "jogadores": p.jogadores.count(),
        "vagas": p.vagas(),
        "cancelada": p.cancelada,
    }


def metodo_nao_permitido():
    return JsonResponse({"erro": "Método não permitido. Use GET."}, status=405)


@csrf_exempt
def lista_quadras(request):
    if request.method != "GET":
        return metodo_nao_permitido()
    quadras = Quadra.objects.all()
    if request.GET.get("modalidade"):
        quadras = quadras.filter(modalidade=request.GET["modalidade"])
    if request.GET.get("cidade"):
        quadras = quadras.filter(cidade=request.GET["cidade"])
    resultado = []
    for q in quadras:
        resultado.append(quadra_para_json(q))
    return JsonResponse({"quadras": resultado})


@csrf_exempt
def lista_peladas(request):
    if request.method != "GET":
        return metodo_nao_permitido()
    peladas = Pelada.objects.filter(cancelada=False, inicio__gte=datetime.now())
    if request.GET.get("modalidade"):
        peladas = peladas.filter(modalidade=request.GET["modalidade"])
    if request.GET.get("cidade"):
        peladas = peladas.filter(quadra__cidade=request.GET["cidade"])
    resultado = []
    for p in peladas:
        resultado.append(pelada_para_json(p))
    return JsonResponse({"peladas": resultado})


@csrf_exempt
def detalhe_pelada(request, pelada_id):
    if request.method != "GET":
        return metodo_nao_permitido()
    pelada = Pelada.objects.filter(id=pelada_id).first()
    if pelada is None:
        return JsonResponse({"erro": "Pelada não encontrada."}, status=404)
    return JsonResponse(pelada_para_json(pelada))


@csrf_exempt
def clima_pelada(request, pelada_id):
    if request.method != "GET":
        return metodo_nao_permitido()
    pelada = Pelada.objects.filter(id=pelada_id).first()
    if pelada is None:
        return JsonResponse({"erro": "Pelada não encontrada."}, status=404)
    previsao = previsao_da_pelada(pelada)
    if previsao is None:
        return JsonResponse({"erro": "Esta pelada foi cancelada."}, status=409)
    previsao["pelada_id"] = pelada.id
    return JsonResponse(previsao)
