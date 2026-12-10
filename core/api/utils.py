"""
Ferramentas comuns da API (usadas pelos três arquivos de core/api/).

@api(["GET", "POST"], login=True) cuida de:
- método HTTP não permitido -> 405
- login exigido e ninguém logado -> 401
- corpo JSON inválido -> 400 (o JSON lido fica em request.dados)
- ErroNegocio -> o status do erro (400, 404 ou 409); ErroPermissao -> 403
Respostas de erro seguem o contrato: {"erro": "...", "detalhes": "..."}.
"""

import json
from functools import wraps

from django.http import JsonResponse

from core.services import ErroNegocio, ErroPermissao


def usuario_id(request):
    """
    Id de quem está logado (ou None).
    TODO back-end (João): depois do login real, deixe só `request.user.id`.
    """
    if request.user.is_authenticated:
        return request.user.id
    return request.session.get("usuario_id")


def erro(mensagem, status, detalhes=""):
    return JsonResponse({"erro": mensagem, "detalhes": detalhes}, status=status)


def api(metodos, login=True):
    def decorador(view):
        @wraps(view)
        def _view(request, *args, **kwargs):
            if request.method not in metodos:
                return erro("Método não permitido", 405)
            if login and not usuario_id(request):
                return erro("Não autenticado", 401, "Faça login para usar esta rota.")
            try:
                request.dados = json.loads(request.body or b"{}")
            except ValueError:
                return erro("JSON inválido", 400)
            try:
                return view(request, *args, **kwargs)
            except ErroPermissao as e:
                return erro("Sem permissão", 403, str(e))
            except ErroNegocio as e:
                return erro("Requisição recusada", e.status, str(e))
        return _view
    return decorador
