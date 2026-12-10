import json
import urllib.request
from datetime import datetime, timedelta


def buscar_previsao(latitude, longitude, inicio, duracao_min):
    if (inicio - datetime.now()).days > 15:
        return None

    dia = inicio.strftime("%Y-%m-%d")
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&hourly=precipitation_probability,precipitation&timezone=America/Sao_Paulo&start_date={dia}&end_date={dia}"

    try:
        resposta = urllib.request.urlopen(url, timeout=5)
        dados = json.loads(resposta.read())
        horarios = dados["hourly"]["time"]
        chances = dados["hourly"]["precipitation_probability"]
        chuvas = dados["hourly"]["precipitation"]
    except Exception:
        return None

    comeco = inicio.replace(minute=0)
    fim = inicio + timedelta(minutes=duracao_min)

    previsao = []
    for i in range(len(horarios)):
        hora = datetime.strptime(horarios[i], "%Y-%m-%dT%H:%M")
        if hora >= comeco and hora < fim:
            previsao.append({"hora": hora.strftime("%H:%M"), "prob": chances[i] or 0, "mm": chuvas[i] or 0})

    if previsao == []:
        return None
    return previsao