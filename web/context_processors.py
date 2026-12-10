from core import services


def usuario_logado(request):
    """
    Disponibiliza {{ usuario }} em todos os templates.
    TODO back-end: com o login real, usar request.user.
    """
    uid = request.session.get("usuario_id")
    return {"usuario": services.obter_usuario(uid) if uid else None}
