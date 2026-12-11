# API do Futup

**Data:** 10/12/2026
**Integrantes:** João Maia, Pedro Maia e Pedro Barbosa
**Versão:** 2.0 (a que foi feita de verdade)

## 1. Para que serve

A API deixa outro sistema consultar as quadras, as peladas e a previsão do tempo do Futup. Ela só serve para **consultar**: não dá para criar, mudar ou apagar nada por ela. Essas coisas são feitas pelo site.

Na Etapa 1 a gente tinha planejado uma API maior, com cadastro, login, times e resultados. Ela ficou menor porque cortamos os times e a fila (ver [`docs/decisoes.md`](../decisoes.md)).

## 2. Como funciona

- Todas as rotas começam com `/api/v1/`.
- Todas usam o método **GET**.
- A resposta é sempre em **JSON**.
- Não precisa de login.
- Os dados de quem joga (e-mail, senha) não aparecem. Da pessoa organizadora, só aparece o nome.

Endereço no site publicado: `https://jmaia.pythonanywhere.com/api/v1/`
Endereço no computador: `http://127.0.0.1:8000/api/v1/`

## 3. Rotas

| Rota | O que mostra |
| --- | --- |
| `GET /api/v1/quadras/` | Lista de quadras |
| `GET /api/v1/peladas/` | Lista das próximas peladas (sem as canceladas e as que já passaram) |
| `GET /api/v1/peladas/<id>/` | Uma pelada |
| `GET /api/v1/peladas/<id>/clima/` | A previsão do tempo da pelada |

### 3.1. Lista de quadras

`GET /api/v1/quadras/`

Filtros (opcionais):

- `modalidade`: `futsal`, `sintetico`, `campo` ou `futevolei`
- `cidade`: por exemplo `Brasília`

Exemplo: `/api/v1/quadras/?modalidade=futsal`

```json
{
  "quadras": [
    {
      "id": 7,
      "nome": "Quadra Central",
      "modalidade": "futsal",
      "endereco": "SQN 208, Bloco A",
      "cidade": "Brasília",
      "latitude": -15.7801,
      "longitude": -47.8829
    }
  ]
}
```

### 3.2. Lista de peladas

`GET /api/v1/peladas/`

Tem os mesmos filtros: `modalidade` e `cidade`.

```json
{
  "peladas": [
    {
      "id": 8,
      "titulo": "Pelada de sábado",
      "modalidade": "futsal",
      "inicio": "2026-12-12T16:00",
      "duracao_min": 90,
      "quadra": { "id": 7, "nome": "Quadra Central", "...": "..." },
      "organizador": "Pedro Maia",
      "capacidade": 20,
      "jogadores": 12,
      "vagas": 8,
      "cancelada": false
    }
  ]
}
```

O que cada campo quer dizer:

| Campo | Significado |
| --- | --- |
| `inicio` | Data e hora do começo da pelada |
| `duracao_min` | Quanto tempo dura, em minutos |
| `capacidade` | Quantas pessoas cabem (times × jogadores por time) |
| `jogadores` | Quantas pessoas já entraram |
| `vagas` | Quantas vagas sobram |

### 3.3. Uma pelada

`GET /api/v1/peladas/<id>/`

Mostra a mesma coisa de um item da lista acima. Aqui aparecem também as peladas canceladas e as que já passaram.

### 3.4. Clima da pelada

`GET /api/v1/peladas/<id>/clima/`

Busca a previsão na Open-Meteo e diz se tem risco de chuva durante a pelada.

```json
{
  "estado": "alerta",
  "chance": 30,
  "mensagem": "Chance de chuva de 25% ou mais durante a pelada.",
  "horas": [
    { "hora": "16:00", "prob": 30, "mm": 0.4 },
    { "hora": "17:00", "prob": 20, "mm": 0.0 }
  ],
  "pelada_id": 8
}
```

O campo `estado` pode ser:

| Estado | Quando |
| --- | --- |
| `sem_chuva` | Chance de chuva menor que 25% |
| `alerta` | Chance de chuva de 25% ou mais |
| `remarcar` | Chance de 50% ou mais, ou chuva forte (7,6 mm/h ou mais) com chance de 40% ou mais |
| `sem_previsao` | Pelada daqui a mais de 15 dias, ou a Open-Meteo não respondeu. Nesse caso `chance` e `horas` vêm como `null` |

## 4. Erros

| Código | Quando acontece | Resposta |
| --- | --- | --- |
| 404 | A pelada não existe | `{"erro": "Pelada não encontrada."}` |
| 405 | Usou outro método que não seja GET (POST, PUT, DELETE...) | `{"erro": "Método não permitido. Use GET."}` |
| 409 | Pediu o clima de uma pelada cancelada | `{"erro": "Esta pelada foi cancelada."}` |

## 5. Onde está o código

- Rotas: `core/urls.py`
- Views da API: `core/views.py`
- Testes: `core/tests/test_api.py`
