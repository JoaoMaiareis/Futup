"""
API de usuários e quadras — responsável: João Maia.
Contrato: docs/api/api.md, seções 3 e 7. Passo a passo: docs/tarefas-backend.md.
"""

from django.http import JsonResponse
from django.urls import path

from core import services

from .utils import api


# EXEMPLO PRONTO (já funciona com o mock e continua funcionando com o banco):
@api(["GET"], login=False)
def quadras(request):
    """GET /api/v1/quadras/?modalidade=&cidade=&busca="""
    lista = services.listar_quadras(
        modalidade=request.GET.get("modalidade", ""),
        cidade=request.GET.get("cidade", ""),
        busca=request.GET.get("busca", ""),
    )
    return JsonResponse({"quadras": lista})


# TODO back-end (João):
# POST usuarios/          -> services.cadastrar_usuario         201
# POST auth/login/        -> services.autenticar + login()      200
# POST auth/logout/       -> logout()                           204
# GET  usuarios/me/       -> services.obter_usuario             200
# POST quadras/           -> services.cadastrar_quadra          201 (409 se duplicada)
# GET  quadras/<id>/      -> services.obter_quadra              200 (404)
# PATCH quadras/<id>/     -> só quem cadastrou                  200 (403)

urlpatterns = [
    path("quadras/", quadras, name="quadras"),
]
