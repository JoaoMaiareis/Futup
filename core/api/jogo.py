"""
API de fila, partidas, reposição e clima — responsável: Pedro Maia.
Contrato: docs/api/api.md, seções 6 e 8. Passo a passo: docs/tarefas-backend.md.
"""

from django.http import JsonResponse
from django.urls import path

from core import services

from .utils import api, usuario_id


# EXEMPLO PRONTO (já funciona com o mock e continua funcionando com o banco):
@api(["GET"], login=False)
def clima(request, pelada_id):
    """GET /api/v1/peladas/<id>/clima/"""
    p = services.obter_pelada(pelada_id, usuario_id(request))
    c = p["clima"]
    return JsonResponse({
        "pelada_id": p["id"],
        "estado": c["estado"],
        "chance_chuva": c["prob_max"],
        "alerta": c["estado"] in ("alerta", "remarcar"),
        "sugerir_reagendamento": c["estado"] == "remarcar",
        "mensagem": c["motivo"],
        "horas": c["horas"],
    })


# TODO back-end (Pedro Maia):
# GET  peladas/<id>/fila/                     -> services.estado_da_fila          200
# GET  peladas/<id>/partidas/                 -> histórico                        200
# POST peladas/<id>/partidas/resultado/       -> services.registrar_resultado     200 (403)
# POST peladas/<id>/substituicoes/            -> services.registrar_substituicao  201 (rota nova: incluir no contrato)
# GET  peladas/<id>/sugestoes-reagendamento/  -> clima["sugestoes"]               200

urlpatterns = [
    path("peladas/<int:pelada_id>/clima/", clima, name="clima"),
]
