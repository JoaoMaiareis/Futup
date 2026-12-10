"""
TODO back-end: modelos do Futup.

Seguir docs/modelagem/banco-de-dados/Modelo_de_Dados_Futup.pdf. Entidades:

- Usuario      -> usar django.contrib.auth (User) ou um modelo próprio com e-mail único
- Quadra       nome, endereco, cidade, latitude, longitude, modalidade, cadastrada_por (FK User)
- Pelada       titulo, inicio, duracao_min, modalidade, max_equipes, distribuicao
               ("sorteio"/"livre"), status, organizador (FK User), quadra (FK Quadra)
- Equipe       pelada (FK), nome ("A", "B"...), ordem_criacao   UNIQUE(pelada, nome)
- Participacao usuario (FK), pelada (FK), equipe (FK, null), data_entrada, status
               UNIQUE(usuario, pelada)
- Partida      pelada, equipe_a, equipe_b, ordem, gols_a (null), gols_b (null), status
- Alerta       pelada, tipo, mensagem, gerado_em, prob_chuva (null, 0..100)

As regras puras (capacidade, fila, clima, quadra duplicada) já estão prontas em
core/regras.py. O código destes models está pronto para copiar em
docs/tarefas-backend.md, passo J2.
"""

from django.db import models  # noqa: F401
