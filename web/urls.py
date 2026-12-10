from django.urls import path

from . import views

app_name = "web"

urlpatterns = [
    path("", views.visao_geral, name="visao_geral"),
    path("entrar/", views.login, name="login"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("sair/", views.sair, name="sair"),

    path("peladas/", views.encontrar_peladas, name="encontrar_peladas"),
    path("peladas/nova/", views.criar_pelada, name="criar_pelada"),
    path("peladas/<int:pelada_id>/", views.detalhes_pelada, name="detalhes_pelada"),
    path("peladas/<int:pelada_id>/entrar/", views.entrar_pelada, name="entrar_pelada"),
    path("peladas/<int:pelada_id>/sair/", views.sair_pelada, name="sair_pelada"),
    path("peladas/<int:pelada_id>/cancelar/", views.cancelar_pelada, name="cancelar_pelada"),
    path("peladas/<int:pelada_id>/remover/<int:usuario_id>/", views.remover_participante,
         name="remover_participante"),
    path("peladas/<int:pelada_id>/times/", views.gerenciar_times, name="gerenciar_times"),
    path("peladas/<int:pelada_id>/fila/", views.fila_resultados, name="fila_resultados"),
    path("minhas-peladas/", views.minhas_peladas, name="minhas_peladas"),

    path("quadras/", views.quadras, name="quadras"),
    path("quadras/nova/", views.cadastrar_quadra, name="cadastrar_quadra"),

    path("perfil/", views.perfil, name="perfil"),
]
