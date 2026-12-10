def avaliar_clima(horas):
    if not horas:
        return {"estado": "sem_previsao", "chance": None, "mensagem": "Sem previsão definida."}

    chance = 0
    chuva_forte = False
    for h in horas:
        if h["prob"] > chance:
            chance = h["prob"]
        if h["prob"] >= 40 and h["mm"] >= 7.6:
            chuva_forte = True

    if chance >= 50:
        return {"estado": "remarcar", "chance": chance, "mensagem": "Chance de chuva de 50% ou mais durante a pelada."}
    if chuva_forte:
        return {"estado": "remarcar", "chance": chance, "mensagem": "Previsão de chuva forte durante a pelada."}
    if chance >= 25:
        return {"estado": "alerta", "chance": chance, "mensagem": "Chance de chuva de 25% ou mais durante a pelada."}
    return {"estado": "sem_chuva", "chance": chance, "mensagem": "Sem chuva prevista."}
