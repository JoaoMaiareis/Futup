# Back-end do Futup: guia do grupo

O **front já está pronto** e funciona com dados de exemplo. Este guia mostra o que falta no **back-end** e onde cada parte entra. O que o professor pede foi tirado do README, da visão, do planejamento, do modelo de dados e do contrato da API.

**O passo a passo de cada pessoa, com código, está em [tarefas-backend.md](tarefas-backend.md).**

## 1. Como o projeto está separado

```text
futup/
├── config/            settings e urls do Django
├── web/               FRONT (pronto): telas, formulários, CSS
│   ├── views.py       só montam as telas, não tocam em dados
│   ├── forms.py, urls.py, templates/, static/
│   └── tests/         testes das telas
└── core/              BACK-END
    ├── services.py    ← FRONTEIRA: única porta entre telas/API e dados (hoje usa mock)
    ├── regras.py      regras de negócio puras e testadas (fila, clima, vagas, quadra duplicada)
    ├── mock.py        dados de exemplo (apagar quando tudo usar o banco)
    ├── models.py      models do Modelo de Dados (a fazer: João)
    ├── api/           API JSON /api/v1/ — um arquivo por pessoa
    │   ├── utils.py     decorador @api (erros, JSON, login)
    │   ├── contas.py    usuários e quadras (João)
    │   ├── peladas.py   peladas e times (Pedro Barbosa)
    │   └── jogo.py      fila, partidas e clima (Pedro Maia)
    ├── urls.py        junta as rotas dos 3 arquivos (não precisa mexer)
    └── tests/         testes das regras (e da API, a fazer)
```

**A regra é uma só:** o back-end troca o corpo das funções de `core/services.py` por consultas aos models, devolvendo dicionários com as mesmas chaves. Com isso as telas continuam funcionando sem mexer em template.

Para achar todos os pontos de troca:

```powershell
Select-String -Path web\*.py, web\templates\web\*.html, web\templates\web\partials\*.html, config\*.py, core\*.py, core\api\*.py -Pattern "TODO back-end"
```

## 2. O que o professor pede

| Exigência | Onde está | Situação |
| --- | --- | --- |
| Python + Django | projeto criado (Django 6.0) | ✅ pronto |
| SQLite no desenvolvimento | `config/settings.py` | ✅ configurado; falta criar os models |
| Models conforme o Modelo de Dados (DER) | `core/models.py` | ⬜ grupo |
| API REST `/api/v1/` conforme `docs/api/api.md` | `core/api/` | ⬜ grupo |
| Autenticação e só o organizador administra a pelada | `services.autenticar` e `_exigir_organizador` | ⬜ grupo (hoje é login de mentira) |
| Integração Open-Meteo com tratamento de falha | `services.clima_da_pelada` | ⬜ grupo (regra pronta em `regras.avaliar_clima`) |
| Validar dados e tratar erros (400/403/404/409) | `ErroNegocio` e `ErroPermissao` em `services.py` | ⬜ grupo, na API |
| Testes (pytest) dos fluxos e das regras | `core/tests/test_regras.py`, `web/tests/` (53 testes) | 🟡 regras e telas prontas; faltam os da API |
| Segredos fora do repositório (RNF10) | `.env` + `.env.example` + `.gitignore` | ✅ pronto |
| README com como executar, configuração e testes | `README.md` §8–§10 | 🟡 base pronta; completar no fim |
| SAST/DAST e publicação | roadmap do README | ⬜ depois |

## 3. Tarefas (backlog do planejamento)

Cada tarefa lista os arquivos e as funções do `services.py` que ela substitui.

### B01: Cadastro, login e controle de acesso · Alta
- [ ] Usar `django.contrib.auth` (User com e-mail único) ou um modelo próprio de usuário.
- [ ] `services.autenticar`, `cadastrar_usuario`, `obter_usuario`, `atualizar_perfil`.
- [ ] Trocar `login_obrigatorio` (em `web/views.py`) por `login_required`, e o `context_processors.usuario_logado` por `request.user`.
- [ ] Remover `SESSION_ENGINE = signed_cookies` de `settings.py`.
- [ ] API: `POST usuarios/`, `POST auth/login/`, `POST auth/logout/`, `GET usuarios/me/`. Decidir o método de autenticação (sessão do Django ou token), que está pendente no contrato.

### B02: Quadras · Alta
- [ ] Model `Quadra` (nome, endereço, cidade, lat/lon `DecimalField(9,6)`, modalidade, cadastrada_por).
- [ ] `services.listar_quadras`, `obter_quadra`, `cadastrar_quadra`, `verificar_quadra_duplicada`, `cidades`.
- [ ] Validar duplicidade **no servidor** com `regras.quadra_duplicada` (hoje 50 m, distância a confirmar).
- [ ] API: `GET/POST quadras/`, `GET/PATCH quadras/{id}/` (PATCH só para quem cadastrou).

### B03: Peladas · Alta
- [ ] Model `Pelada` (titulo, inicio, duracao_min, modalidade, max_equipes, distribuicao, status, organizador, quadra).
- [ ] `services.listar_peladas` (filtros: busca, modalidade, cidade, data, só com vagas), `obter_pelada`, `criar_pelada`, `minhas_peladas`.
- [ ] Validar: modalidade da quadra igual à da pelada, `max_times` dentro do limite, data futura, duração positiva.
- [ ] Ao criar, gerar os times A e B, e o organizador entra se marcou "Também vou jogar".
- [ ] API: `GET/POST peladas/`, `GET/PATCH peladas/{id}/`.

### B04: Entrada e saída · Alta
- [ ] Model `Participacao` com `UniqueConstraint(usuario, pelada)`.
- [ ] `services.entrar_na_pelada` (checar vaga **dentro de `transaction.atomic`** com `select_for_update`; responder 409 quando estiver cheia), `sair_da_pelada`.
- [ ] API: `GET/POST peladas/{id}/participantes/`, `DELETE peladas/{id}/participantes/me/`.

### B05: Times · Alta
- [ ] Model `Equipe` com `UniqueConstraint(pelada, nome)` e `ordem_criacao`.
- [ ] `services.criar_time`, `sortear_times` (só times com vaga), `mover_jogador`.
- [ ] API: `GET/POST peladas/{id}/times/`, `POST peladas/{id}/times/sortear/`, `GET times/{id}/participantes/`, `PATCH times/{id}/participantes/{usuario_id}/`.

### B06: Fila e resultados · Alta
- [ ] Model `Partida` (equipe_a, equipe_b, ordem, gols_a, gols_b, status).
- [ ] Decidir como guardar a ordem da fila: um campo `posicao_fila` na Equipe ou uma tabela `MOVIMENTACAO_FILA` (o modelo de dados deixa em aberto).
- [ ] `services.estado_da_fila`, `registrar_resultado`, usando `regras.aplicar_resultado`, que já está pronta e testada, dentro de uma transação.
- [ ] API: `GET peladas/{id}/fila/`, `GET/POST peladas/{id}/partidas/`, `PATCH partidas/{id}/resultado/`.

### B07: Permissões do organizador · Alta
- [ ] Toda ação de organizador verifica `pelada.organizador == request.user` (403 quando não for).
- [ ] `services.cancelar_pelada`, `remover_participante`. A API ainda não tem rota para **remover participante**: incluir no contrato.

### B08: Clima (Open-Meteo) · Média
- [ ] `core/clima.py`: chamar `https://api.open-meteo.com/v1/forecast` com `latitude`, `longitude`, `hourly=precipitation_probability,precipitation`, `timezone=America/Sao_Paulo`, usando timeout. Biblioteca sugerida: `urllib.request` (sem dependência nova) ou `requests`.
- [ ] Pegar as horas que a pelada toca (fim fora de hora cheia é tratado como `:00`) e montar a lista `[{hora, prob, mm}]`.
- [ ] Em erro, timeout ou data sem previsão, passar `None` para cair em **"sem previsão definida"**.
- [ ] `services.clima_da_pelada` e as sugestões de remarcação (mesmo dia, 1 h antes ou depois da chuva).
- [ ] Model `Alerta` (opcional: guardar os alertas gerados).
- [ ] API: `GET peladas/{id}/clima/`, `GET peladas/{id}/sugestoes-reagendamento/`.
- [ ] Testar com respostas falsas (`unittest.mock.patch`), sem chamar a API de verdade nos testes.

### B09: Reposição durante a partida · Média
- [ ] `services.registrar_substituicao`. A regra (só entra quem está na posição 3 em diante) está em `regras.pode_substituir`.
- [ ] Decidir como registrar no resultado (tabela `SUBSTITUICAO`?) e incluir a rota no contrato.

### B10: Testes, revisão e README · Alta
- [ ] Testes da API em `core/tests/` (pytest-django): cadastro, pelada cheia (409), não organizador (403), fila depois do resultado, clima com a API fora do ar.
- [ ] Atualizar o README: tabela de tecnologias, endpoints implementados e cobertura.

## 4. Divisão

As partes tocam arquivos diferentes, para evitar conflito no Git. Passo a passo em [tarefas-backend.md](tarefas-backend.md).

| Parte | Tarefas | Responsável |
| --- | --- | --- |
| Models, usuários e quadras | todos os models, B01, B02 | João Maia |
| Peladas, participantes e times | B03, B04, B05 | Pedro Barbosa |
| Fila, reposição e clima | B06, B09, B08 | Pedro Maia |
| Permissões e testes | B07 e B10, cada um nas suas funções | todos |

Ordem: os **models do João primeiro** (todos dependem deles). Enquanto isso, os outros fazem as rotas da API, que já funcionam com o mock.

## 5. Decisões pendentes do grupo

Estes pontos vêm de `docs/decisoes.md` e de `docs/api/api.md` §11. O [tarefas-backend.md](tarefas-backend.md), na seção 0, já traz uma decisão inicial para cada um, para ninguém ficar travado.

- Método de autenticação da API (sessão ou token).
- Como o jogador escolhe o time nos "times livres" (o front já deixa escolher um time com vaga).
- Como registrar a reposição e o que fazer quando ninguém está descansando.
- Distância para considerar uma quadra duplicada (o front usa **50 m**).
- Limite de chuva forte (o front usa **7,6 mm/h**, como no README).
- Como guardar a ordem da fila.

## 6. Como rodar

```powershell
uv venv --python 3.14 .venv
uv pip install --python .venv -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
```

Abra http://127.0.0.1:8000/. No modo demonstração qualquer e-mail e senha entram. Use `pedro.maia@email.com` para ver as telas de organizador. Para os testes, rode `.venv\Scripts\python.exe -m pytest`.
