"""
Rotas da API /api/v1/ (contrato em docs/api/api.md).

Cada pessoa mexe só no SEU arquivo dentro de core/api/ — este arquivo não
precisa ser alterado, o que evita conflito no Git.
"""

from core.api import contas, jogo, peladas

app_name = "core"

urlpatterns = contas.urlpatterns + peladas.urlpatterns + jogo.urlpatterns
