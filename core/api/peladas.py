"""
API de peladas, participantes e times — responsável: Pedro Barbosa.
Contrato: docs/api/api.md, seções 4 e 5. Passo a passo: docs/tarefas-backend.md.
"""

from django.http import JsonResponse
from django.urls import path

from core import services

from .utils import api, usuario_id


# EXEMPLO PRONTO (já funciona com o mock e continua funcionando com o banco):
@api(["GET"], login=False)
def peladas(request):
    """GET /api/v1/peladas/?modalidade=&cidade=&data=&busca=&so_com_vagas=1"""
    lista = services.listar_peladas(
        usuario_id(request),
        busca=request.GET.get("busca", ""),
        modalidade=request.GET.get("modalidade", ""),
        cidade=request.GET.get("cidade", ""),
        data=request.GET.get("data", ""),
        so_com_vagas=request.GET.get("so_com_vagas") == "1",
    )
    campos = ["id", "titulo", "modalidade", "inicio", "situacao", "capacidade", "ocupadas", "vagas"]
    return JsonResponse({"peladas": [{c: p[c] for c in campos} for p in lista]})


# TODO back-end (Pedro Barbosa):
# POST peladas/                               -> services.criar_pelada            201
# GET  peladas/<id>/                          -> services.obter_pelada            200 (404)
# PATCH peladas/<id>/                         -> só organizador                   200 (403)
# GET  peladas/<id>/participantes/            -> lista de participantes           200
# POST peladas/<id>/participantes/            -> services.entrar_na_pelada        201 (409 cheia)
# DELETE peladas/<id>/participantes/me/       -> services.sair_da_pelada          204
# POST peladas/<id>/cancelar/                 -> services.cancelar_pelada         200 (403)
# GET/POST peladas/<id>/times/                -> times / services.criar_time      200/201
# POST peladas/<id>/times/sortear/            -> services.sortear_times           200
# PATCH times/<letra>/participantes/<uid>/    -> services.mover_jogador           200

urlpatterns = [
    path("peladas/", peladas, name="peladas"),
]
