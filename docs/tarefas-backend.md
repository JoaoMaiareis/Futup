# Futup: o que está pronto e o que falta

## Como o projeto está organizado

```text
futup/
├── config/                 settings e urls do Django
├── core/                   banco, API e clima
│   ├── models.py           Quadra e Pelada (usuários: User do Django)
│   ├── views.py            API JSON em /api/v1/
│   ├── clima.py            previsão da Open-Meteo
│   ├── regras.py           regra do clima (sem chuva, alerta, remarcar, sem previsão)
│   ├── management/commands/popular_demo.py   dados de exemplo
│   └── tests/              testes do clima, das regras e da API
└── web/                    telas
    ├── views.py, forms.py, urls.py
    ├── templates/web/      HTML
    ├── static/web/css/     CSS
    └── tests/              testes das telas
```

## O que está pronto

| Parte | Situação |
| --- | --- |
| Banco SQLite com models e migrations | ✅ |
| Login, cadastro e sair (contas do Django) | ✅ |
| Encontrar peladas com filtros (busca, modalidade, cidade, data, só com vagas) | ✅ |
| Criar, ver, entrar, sair e cancelar pelada | ✅ |
| Vagas calculadas pela modalidade | ✅ |
| Quadras: listar com filtros e cadastrar, com aviso de quadra repetida | ✅ |
| Previsão do tempo (Open-Meteo) na tela da pelada | ✅ |
| API JSON (só consulta) | ✅ |
| Testes (pytest) | ✅ 44 testes |

**Ficou de fora para simplificar:** times, sorteio, fila de times, placar e reposição. Registrar essa mudança de escopo no `docs/decisoes.md`.

## API pronta

| Rota | Método | O que devolve |
| --- | --- | --- |
| `/api/v1/peladas/?modalidade=&cidade=` | GET | Peladas futuras e não canceladas |
| `/api/v1/peladas/<id>/` | GET | Uma pelada (404 se não existir) |
| `/api/v1/peladas/<id>/clima/` | GET | Previsão do tempo da pelada |
| `/api/v1/quadras/?modalidade=&cidade=` | GET | Quadras |

Qualquer método que não seja GET devolve 405.

## Como rodar

```powershell
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py popular_demo
.venv\Scripts\python.exe manage.py runserver
```

Conta de teste: `pedro.maia@email.com`, senha `futup123`.

Testes:

```powershell
.venv\Scripts\python.exe -m pytest
```

## O que falta (divisão)

| Quem | Tarefa |
| --- | --- |
| **Pedro Barbosa** | Atualizar o `docs/api/api.md` com as 4 rotas acima (exemplos de resposta JSON e códigos 200, 404 e 405). Registrar no `docs/decisoes.md` o que saiu do escopo. |
| **João Maia** | Publicar o site (por exemplo no PythonAnywhere, com HTTPS, `DJANGO_DEBUG=0` e `DJANGO_ALLOWED_HOSTS` com o endereço do site). Colocar o link no README. |
| **Todos** | SAST (Bandit), DAST (OWASP ZAP no site publicado) e a apresentação. |
