# Back-end do Futup: o que cada um faz, passo a passo

| Quem | Parte | Arquivos que só essa pessoa mexe |
| --- | --- | --- |
| **João Maia** | Banco (models), login e quadras | `core/models.py`, `core/admin.py`, `core/management/`, `core/api/contas.py`, `web/views.py` (só o login) |
| **Pedro Barbosa** | Peladas, participantes e times | `core/api/peladas.py` |
| **Pedro Maia** | Fila, resultados, reposição e clima | `core/clima.py`, `core/api/jogo.py` |
| **Todos** | Cada um troca as funções da sua parte em `core/services.py` | `core/services.py` (cada um só no seu bloco) |

Os trechos de código deste guia foram testados no projeto. Podem copiar, mas **leiam e entendam antes**, porque o professor vai perguntar.

---

## 0. Decisões já tomadas para não travar ninguém

Se o grupo discordar de alguma, mude **antes** do passo J2 do João.

| Pendência | Decisão para começar |
| --- | --- |
| Login | Sessão do Django (`django.contrib.auth`). Sem token por enquanto. |
| Usuário | Modelo próprio `Usuario` (e-mail único, nome, cidade). |
| Ordem da fila | Campo `posicao_fila` na `Equipe` (1 e 2 jogam; 3 em diante descansam). |
| Reposição | Tabela `Substituicao` ligada à partida em andamento. |
| Saída da pelada | A participação fica com `status="saiu"`, e a pessoa pode voltar depois. |
| Quadra duplicada | 50 m + mesmo endereço e cidade (já em `core/regras.py`). |
| Chuva forte | 7,6 mm/h (já em `core/regras.py`). |

---

## 1. Todos: preparar o computador (primeiro dia)

```powershell
git pull
uv venv --python 3.14 .venv
uv pip install --python .venv -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python.exe manage.py migrate
.venv\Scripts\python.exe manage.py runserver
```

Abra http://127.0.0.1:8000/ e entre com qualquer e-mail. Depois rode os testes, que devem passar todos:

```powershell
.venv\Scripts\python.exe -m pytest
```

**Como o código está organizado (leiam antes de começar):**

- `core/services.py` é a **única** porta para os dados. As telas (`web/views.py`) e a API (`core/api/*.py`) só chamam funções daqui.
- Hoje essas funções usam `core/mock.py` (dados na memória). O trabalho de vocês é **trocar o corpo de cada função por consultas ao banco** e devolver um dicionário **com as mesmas chaves**. Feito isso, as telas continuam funcionando sozinhas.
- `core/regras.py` tem as regras prontas e testadas (vagas, fila, clima, quadra duplicada). **Usem essas funções, não reescrevam.**
- Os erros de regra levantam `ErroNegocio("mensagem", status=409)` ou `ErroPermissao`. A API converte esses erros em JSON e no código HTTP certo (`core/api/utils.py`).

**Regras do Git:**

1. Cada um trabalha na sua branch: `git checkout -b feat/<nome>`.
2. Commits pequenos: `feat: adiciona model Pelada`.
3. Abrir um pull request para a `main`. Outra pessoa do grupo revisa antes do merge.
4. Antes de abrir o PR: `git pull origin main` e `pytest` passando.

**Ordem de trabalho:**

```text
Dia 1-2   João: models + migração + popular_demo   →  PR "models" (todos esperam este merge para usar o banco)
          Barbosa e Pedro Maia: rotas da API usando o services atual (funciona com o mock, não precisa do banco)
          Pedro Maia: core/clima.py (não precisa do banco)
Dia 3+    Cada um troca as funções da sua parte em core/services.py para o banco
Fim       Todos: testes da sua parte, apagar core/mock.py, atualizar README
```

---

## 2. João Maia: banco, login e quadras

### J1. Criar a branch

```powershell
git checkout -b feat/models-login
```

### J2. Escrever os models (é a tarefa mais urgente, todos dependem dela)

Substitua todo o conteúdo de `core/models.py` por:

```python
from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import F, Q

MODALIDADES = [
    ("futsal", "Futsal"),
    ("sintetico", "Campo sintético"),
    ("campo", "Futebol de campo"),
    ("futevolei", "Futevôlei"),
]


class Usuario(AbstractUser):
    """Usuário do Futup. Entra com e-mail; `username` recebe o próprio e-mail."""
    nome = models.CharField(max_length=150)
    email = models.EmailField(unique=True)
    cidade = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return self.nome or self.email


class Quadra(models.Model):
    nome = models.CharField(max_length=120)
    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=120)
    latitude = models.DecimalField(max_digits=9, decimal_places=6)
    longitude = models.DecimalField(max_digits=9, decimal_places=6)
    modalidade = models.CharField(max_length=20, choices=MODALIDADES)
    cadastrada_por = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
                                       null=True, related_name="quadras")

    def __str__(self):
        return f"{self.nome} ({self.cidade})"


class Pelada(models.Model):
    class Distribuicao(models.TextChoices):
        SORTEIO = "sorteio", "Times sorteados"
        LIVRE = "livre", "Times livres"

    class Status(models.TextChoices):
        ABERTA = "aberta", "Aberta"
        CANCELADA = "cancelada", "Cancelada"

    titulo = models.CharField(max_length=120)
    inicio = models.DateTimeField()
    duracao_min = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    modalidade = models.CharField(max_length=20, choices=MODALIDADES)
    max_equipes = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(7)])
    distribuicao = models.CharField(max_length=10, choices=Distribuicao.choices)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.ABERTA)
    organizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                    related_name="peladas_organizadas")
    quadra = models.ForeignKey(Quadra, on_delete=models.PROTECT, related_name="peladas")

    class Meta:
        ordering = ["inicio"]
        constraints = [
            models.CheckConstraint(condition=Q(duracao_min__gt=0), name="pelada_duracao_positiva"),
        ]

    def __str__(self):
        return self.titulo


class Equipe(models.Model):
    pelada = models.ForeignKey(Pelada, on_delete=models.CASCADE, related_name="equipes")
    nome = models.CharField(max_length=10)                   # "A", "B", ...
    ordem_criacao = models.PositiveSmallIntegerField()
    posicao_fila = models.PositiveSmallIntegerField()        # 1 e 2 jogam; 3+ descansam

    class Meta:
        ordering = ["posicao_fila"]
        constraints = [
            models.UniqueConstraint(fields=["pelada", "nome"], name="equipe_nome_unico_na_pelada"),
        ]

    def __str__(self):
        return f"Time {self.nome}"


class Participacao(models.Model):
    class Status(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        SAIU = "saiu", "Saiu"
        REMOVIDA = "removida", "Removida pelo organizador"

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="participacoes")
    pelada = models.ForeignKey(Pelada, on_delete=models.CASCADE, related_name="participacoes")
    equipe = models.ForeignKey(Equipe, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name="participacoes")
    data_entrada = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.ATIVA)

    class Meta:
        constraints = [
            # Só uma participação ATIVA por pessoa em cada pelada (pode sair e voltar).
            models.UniqueConstraint(fields=["usuario", "pelada"], condition=Q(status="ativa"),
                                    name="uma_participacao_ativa_por_pelada"),
        ]


class Partida(models.Model):
    class Status(models.TextChoices):
        EM_ANDAMENTO = "em_andamento", "Em andamento"
        FINALIZADA = "finalizada", "Finalizada"

    pelada = models.ForeignKey(Pelada, on_delete=models.CASCADE, related_name="partidas")
    equipe_a = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name="+")
    equipe_b = models.ForeignKey(Equipe, on_delete=models.CASCADE, related_name="+")
    ordem = models.PositiveIntegerField()
    gols_a = models.PositiveSmallIntegerField(null=True, blank=True)
    gols_b = models.PositiveSmallIntegerField(null=True, blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.EM_ANDAMENTO)

    class Meta:
        ordering = ["ordem"]
        constraints = [
            models.CheckConstraint(condition=~Q(equipe_a=F("equipe_b")), name="partida_equipes_diferentes"),
        ]


class Substituicao(models.Model):
    """Reposição durante uma partida (B09). Quem entra volta ao time no fim da partida."""
    partida = models.ForeignKey(Partida, on_delete=models.CASCADE, related_name="substituicoes")
    sai = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    entra = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")


class Alerta(models.Model):
    pelada = models.ForeignKey(Pelada, on_delete=models.CASCADE, related_name="alertas")
    tipo = models.CharField(max_length=30)                   # "alerta" | "remarcar" | "sem_previsao"
    mensagem = models.TextField()
    gerado_em = models.DateTimeField(auto_now_add=True)
    prob_chuva = models.PositiveSmallIntegerField(null=True, blank=True, validators=[MaxValueValidator(100)])
```

No fim de `config/settings.py`, acrescente:

```python
AUTH_USER_MODEL = "core.Usuario"
```

Crie a migração. **Apague o `db.sqlite3` antes**, porque o usuário próprio precisa de um banco novo:

```powershell
Remove-Item db.sqlite3
.venv\Scripts\python.exe manage.py makemigrations core
.venv\Scripts\python.exe manage.py migrate
```

Em `core/admin.py`, registre os models para ver os dados em `/admin/`:

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Alerta, Equipe, Participacao, Partida, Pelada, Quadra, Substituicao, Usuario

admin.site.register(Usuario, UserAdmin)
for modelo in (Quadra, Pelada, Equipe, Participacao, Partida, Substituicao, Alerta):
    admin.site.register(modelo)
```

### J3. Comando que enche o banco com os dados de exemplo

Crie as pastas `core/management/commands/`, cada uma com um `__init__.py` vazio. Depois crie o arquivo `core/management/commands/popular_demo.py`:

```python
"""python manage.py popular_demo — apaga os dados e carrega os exemplos de core/mock.py."""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from core import mock
from core.models import (Alerta, Equipe, Participacao, Partida, Pelada, Quadra,
                         Substituicao, Usuario)


class Command(BaseCommand):
    help = "Carrega os dados de exemplo (core/mock.py) no banco."

    @transaction.atomic
    def handle(self, *args, **options):
        for modelo in (Alerta, Substituicao, Partida, Participacao, Equipe, Pelada, Quadra):
            modelo.objects.all().delete()
        Usuario.objects.filter(is_superuser=False).delete()

        usuarios = {}
        for u in mock.USUARIOS:
            usuarios[u["id"]] = Usuario.objects.create_user(
                username=u["email"], email=u["email"], password="futup123",
                nome=u["nome"], cidade=u["cidade"])

        quadras = {}
        for q in mock.QUADRAS:
            quadras[q["id"]] = Quadra.objects.create(
                nome=q["nome"], endereco=q["endereco"], cidade=q["cidade"],
                latitude=q["lat"], longitude=q["lon"], modalidade=q["modalidade"],
                cadastrada_por=usuarios[q["cadastrada_por"]])

        for p in mock.PELADAS:
            pelada = Pelada.objects.create(
                titulo=p["titulo"], inicio=timezone.make_aware(p["inicio"]),
                duracao_min=p["duracao_min"], modalidade=p["modalidade"],
                max_equipes=p["max_times"], distribuicao=p["distribuicao"], status=p["status"],
                organizador=usuarios[p["organizador_id"]], quadra=quadras[p["quadra_id"]])
            equipes = {}
            for ordem, letra in enumerate(p["times"], start=1):
                equipes[letra] = Equipe.objects.create(
                    pelada=pelada, nome=letra, ordem_criacao=ordem,
                    posicao_fila=p["fila"].index(letra) + 1)
            for x in p["participantes"]:
                Participacao.objects.create(usuario=usuarios[x["usuario_id"]], pelada=pelada,
                                            equipe=equipes.get(x["time"]))
            for pt in p["partidas"]:
                Partida.objects.create(
                    pelada=pelada, equipe_a=equipes[pt["a"]], equipe_b=equipes[pt["b"]],
                    ordem=pt["ordem"], gols_a=pt["gols_a"], gols_b=pt["gols_b"], status="finalizada")

        self.stdout.write(self.style.SUCCESS(
            f"{len(usuarios)} usuários, {len(quadras)} quadras e {len(mock.PELADAS)} peladas criados. "
            "Senha de todos: futup123"))
```

Rode o comando e confira:

```powershell
.venv\Scripts\python.exe manage.py popular_demo
.venv\Scripts\python.exe manage.py createsuperuser
```

Depois abra `/admin/` e veja os dados.

**Abra o PR "models" agora.** Os outros dois precisam dele. Depois do merge, avise o grupo: "rodem `git pull`, apaguem o `db.sqlite3` e rodem `migrate` e `popular_demo`".

### J4. Usuários no `core/services.py` (bloco "usuários")

No topo de `core/services.py`, acrescente:

```python
from .models import Usuario


def usuario_para_dict(u):
    return {"id": u.id, "nome": u.nome, "email": u.email, "cidade": u.cidade}
```

Troque as funções:

```python
def obter_usuario(usuario_id):
    u = Usuario.objects.filter(id=usuario_id).first()
    return usuario_para_dict(u) if u else None


def autenticar(email, senha):
    from django.contrib.auth import authenticate
    if not email or not senha:
        raise ErroNegocio("Informe e-mail e senha.")
    u = authenticate(username=email.strip().lower(), password=senha)
    if u is None:
        raise ErroNegocio("E-mail ou senha incorretos.", status=401)
    return u                      # devolve o OBJETO (a view precisa dele para o login)


def cadastrar_usuario(nome, email, senha, cidade):
    email = email.strip().lower()
    if Usuario.objects.filter(email=email).exists():
        raise ErroNegocio("Já existe uma conta com esse e-mail.", status=409)
    return Usuario.objects.create_user(username=email, email=email, password=senha,
                                       nome=nome.strip(), cidade=cidade.strip())
```

`atualizar_perfil` e `estatisticas_usuario` ficam parecidas: use `Usuario.objects.get`, `.save()` e `.count()`. Em `estatisticas_usuario`, conte as participações com `status="ativa"`.

### J5. Trocar o login de mentira pelo real

**Em `web/views.py`:**

- `login`: depois de `usuario = _executar(...)`, troque `request.session["usuario_id"] = usuario["id"]` por `auth_login(request, usuario)` (`from django.contrib.auth import login as auth_login`). Na mensagem de boas-vindas, use `usuario.nome`.
- `cadastro`: a mesma troca.
- `sair`: troque `request.session.flush()` por `auth_logout(request)`.
- `_uid(request)`: troque por `return request.user.id if request.user.is_authenticated else None`.
- `login_obrigatorio`: troque o `if` por `if not request.user.is_authenticated:`.

**Em `web/context_processors.py`:** use `request.user.id` no lugar de `request.session.get("usuario_id")`.

**Em `core/api/utils.py`:** em `usuario_id`, deixe só `return request.user.id if request.user.is_authenticated else None`.

**Em `config/settings.py`:** apague a linha `SESSION_ENGINE = ...` e rode `migrate`.

**Na tela de login** (`web/templates/web/login.html`), troque o aviso de demonstração por: "Usuários de exemplo: senha futup123".

Confira: entrar com `pedro.maia@email.com` e senha `futup123` funciona; com senha errada, aparece o erro.

### J6. Quadras no `core/services.py` (bloco "quadras")

```python
from .models import Quadra


def quadra_para_dict(q):
    return {"id": q.id, "nome": q.nome, "endereco": q.endereco, "cidade": q.cidade,
            "lat": float(q.latitude), "lon": float(q.longitude),
            "modalidade": q.modalidade, "cadastrada_por": q.cadastrada_por_id}


def obter_quadra(quadra_id):
    q = Quadra.objects.filter(id=quadra_id).first()
    return _detalhar_quadra(quadra_para_dict(q)) if q else None


def listar_quadras(modalidade="", cidade="", busca=""):
    qs = Quadra.objects.all()
    if modalidade:
        qs = qs.filter(modalidade=modalidade)
    if cidade:
        qs = qs.filter(cidade=cidade)
    if busca:
        qs = qs.filter(Q(nome__icontains=busca) | Q(endereco__icontains=busca))   # from django.db.models import Q
    return [_detalhar_quadra(quadra_para_dict(q)) for q in qs]
```

- `cidades()`: `sorted(set(Quadra.objects.values_list("cidade", flat=True)))`.
- `verificar_quadra_duplicada(dados)`: passe para `regras.quadra_duplicada(dados, [quadra_para_dict(q) for q in Quadra.objects.filter(cidade__iexact=dados["cidade"])])`.
- `cadastrar_quadra`: `Quadra.objects.create(nome=..., latitude=dados["lat"], longitude=dados["lon"], ..., cadastrada_por_id=usuario_id)` e depois `return obter_quadra(q.id)`.

### J7. API de usuários e quadras (`core/api/contas.py`)

O arquivo já tem `GET quadras/` funcionando como exemplo e a lista do que falta. Exemplo de POST:

```python
@api(["POST"])
def cadastrar_quadra(request):
    d = request.dados
    q = services.cadastrar_quadra({"nome": d["nome"], "cidade": d["cidade"], "endereco": d["endereco"],
                                   "lat": float(d["latitude"]), "lon": float(d["longitude"]),
                                   "modalidade": d["modalidade"]}, usuario_id(request))
    return JsonResponse({"id": q["id"], "nome": q["nome"], "cidade": q["cidade"],
                         "modalidade": q["modalidade"]}, status=201)
```

**Atenção:** `quadras/` atende GET e POST. Junte os dois numa view só, com `@api(["GET", "POST"], login=False)`, e verifique `request.method` dentro dela. Quando for POST, se `usuario_id(request)` for vazio, devolva `erro("Não autenticado", 401)`.

Campos que faltam no JSON viram `KeyError`. Trate com `try/except KeyError` e devolva `erro("Campos obrigatórios ausentes", 400)`.

### J8. Testes (`core/tests/test_contas.py`)

```python
import pytest
from django.test import Client

pytestmark = pytest.mark.django_db


def test_cadastro_e_login():
    c = Client()
    r = c.post("/api/v1/usuarios/", {"nome": "Ana", "email": "ana@x.com", "senha": "SenhaForte123"},
               content_type="application/json")
    assert r.status_code == 201 and "senha" not in r.json()
    r = c.post("/api/v1/auth/login/", {"email": "ana@x.com", "senha": "errada"}, content_type="application/json")
    assert r.status_code == 401


def test_quadra_duplicada_409(): ...      # cadastre a mesma quadra 2x e espere 409
def test_post_quadra_sem_login_401(): ...
```

Também ajuste `web/tests/test_telas.py`, porque agora o login é real e os dados vêm do banco:

- marque o arquivo com `pytestmark = pytest.mark.django_db`;
- crie uma fixture que rode `call_command("popular_demo")` (`from django.core.management import call_command`);
- faça o login com `client.login(username="pedro.maia@email.com", password="futup123")`;
- troque os ids fixos (`/peladas/1/`) por ids buscados no banco (`Pelada.objects.get(titulo=...)`).

Quando o Pedro Maia ligar o clima (P4), o teste dos 4 estados do clima precisa simular a Open-Meteo com `patch`. Ele ajusta esse teste.

---

## 3. Pedro Barbosa: peladas, participantes e times

### B1. Antes do banco (dia 1): rotas da API

Branch: `git checkout -b feat/peladas`.

Em `core/api/peladas.py` já existe `GET peladas/` funcionando como exemplo. Faça as outras rotas da lista que está no arquivo, sempre chamando `services`. Elas **já funcionam com o mock** e vão continuar funcionando quando o banco entrar. Exemplo:

```python
@api(["POST"])
def participantes(request, pelada_id):
    services.entrar_na_pelada(pelada_id, usuario_id(request), request.dados.get("time_id"))
    return JsonResponse({"mensagem": "Participação confirmada.", "pelada_id": pelada_id,
                         "usuario_id": usuario_id(request)}, status=201)

urlpatterns = [
    path("peladas/", peladas, name="peladas"),
    path("peladas/<int:pelada_id>/participantes/", participantes, name="participantes"),
    # ...
]
```

Quando uma URL tem GET e POST, use uma view só com `@api(["GET", "POST"])` e um `if request.method == "POST":`. No front os times são letras ("A"), então `time_id` recebe a letra.

Para testar no navegador, entre no site e abra http://127.0.0.1:8000/api/v1/peladas/. Para POST, use os testes (B4).

### B2. Depois do merge dos models: leitura das peladas pelo banco

Depois do merge dos models, rode `git pull origin main`, apague o `db.sqlite3` e rode `migrate` e `popular_demo`.

Em `core/services.py`, acrescente o adaptador. Ele converte a Pelada do banco **no mesmo formato do mock**, e com isso `_detalhar`, `estado_da_fila` e as telas continuam funcionando sem mudança:

```python
from django.utils import timezone

from .models import Equipe, Participacao, Pelada


def pelada_para_dict(p):
    """Converte uma Pelada do banco no MESMO formato de dicionário do mock."""
    equipes = list(p.equipes.all())
    ativas = p.participacoes.filter(status="ativa").select_related("equipe")
    finalizadas = (p.partidas.filter(status="finalizada")
                   .select_related("equipe_a", "equipe_b").prefetch_related("substituicoes"))
    atual = p.partidas.filter(status="em_andamento").first()

    def vencedor(pt):
        if pt.gols_a > pt.gols_b:
            return pt.equipe_a.nome
        if pt.gols_b > pt.gols_a:
            return pt.equipe_b.nome
        return None

    return {
        "id": p.id, "titulo": p.titulo, "modalidade": p.modalidade,
        "inicio": timezone.localtime(p.inicio).replace(tzinfo=None),
        "duracao_min": p.duracao_min, "quadra_id": p.quadra_id,
        "organizador_id": p.organizador_id, "distribuicao": p.distribuicao,
        "max_times": p.max_equipes, "status": p.status,
        "participantes": [{"usuario_id": x.usuario_id, "time": x.equipe.nome if x.equipe else None}
                          for x in ativas],
        "times": [e.nome for e in sorted(equipes, key=lambda e: e.ordem_criacao)],
        "fila": [e.nome for e in sorted(equipes, key=lambda e: e.posicao_fila)],
        "partidas": [{"ordem": pt.ordem, "a": pt.equipe_a.nome, "b": pt.equipe_b.nome,
                      "gols_a": pt.gols_a, "gols_b": pt.gols_b, "vencedor": vencedor(pt),
                      "subs": [{"sai_id": s.sai_id, "entra_id": s.entra_id} for s in pt.substituicoes.all()]}
                     for pt in finalizadas],
        "substituicoes": ([{"sai_id": s.sai_id, "entra_id": s.entra_id} for s in atual.substituicoes.all()]
                          if atual else []),
        "previsao": None,     # Pedro Maia troca por clima.previsao_da_pelada(p)
        "sugestoes": [],
    }


def _pelada_do_banco(pelada_id, travar=False):
    qs = Pelada.objects.select_for_update() if travar else Pelada.objects
    p = qs.filter(id=pelada_id).first()
    if p is None:
        raise ErroNegocio("Pelada não encontrada.", status=404)
    return p


def _bruta(pelada_id):
    return pelada_para_dict(_pelada_do_banco(pelada_id))
```

Troque também `listar_peladas`: em vez de `mock.PELADAS`, percorra `Pelada.objects.select_related("quadra")` e chame `_detalhar(pelada_para_dict(p), usuario_id)`. Os filtros podem continuar como estão.

**Pronto: todas as telas de leitura passam a vir do banco.** Avise o Pedro Maia, porque ele depende desse passo.

### B3. Escrita pelo banco

Agora `_bruta` devolve uma **cópia**. Alterar o dicionário não salva nada. Cada função que altera dados precisa ser reescrita com o ORM, **dentro de `transaction.atomic()`**. Modelo pronto:

```python
from django.db import transaction


def entrar_na_pelada(pelada_id, usuario_id, time=None):
    with transaction.atomic():
        pelada = _pelada_do_banco(pelada_id, travar=True)   # trava: duas pessoas na última vaga
        d = _detalhar(pelada_para_dict(pelada), usuario_id)
        if d["situacao"] == "cancelada":
            raise ErroNegocio("Esta pelada foi cancelada.", status=409)
        if d["participo"]:
            raise ErroNegocio("Você já está nesta pelada.", status=409)
        if d["cheia"]:
            raise ErroNegocio("Pelada cheia: não há mais vagas.", status=409)
        equipe = None
        if time:
            if pelada.distribuicao != "livre":
                raise ErroNegocio("Nesta pelada os times são sorteados pelo organizador.")
            alvo = next((t for t in d["times_detalhe"] if t["letra"] == time), None)
            if alvo is None or alvo["vagas"] <= 0:
                raise ErroNegocio(f"O time {time} não tem vaga.")
            equipe = pelada.equipes.get(nome=time)
        Participacao.objects.create(usuario_id=usuario_id, pelada=pelada, equipe=equipe)
```

Faça o mesmo com as outras funções. As validações continuam as mesmas da versão com mock:

| Função | O que fazer no banco |
| --- | --- |
| `criar_pelada` | `Pelada.objects.create(...)` com `inicio=timezone.make_aware(dados["inicio"])` e `max_equipes=dados["max_times"]`. Crie as equipes A e B (`ordem_criacao` e `posicao_fila` 1 e 2). Se `vou_jogar`, crie a `Participacao` do organizador. Devolva `{"id": pelada.id}`. Para a data futura, compare com `timezone.now()`. |
| `sair_da_pelada` / `remover_participante` | Pegue a participação ativa e salve `status="saiu"` ou `"removida"`, com `equipe=None`. |
| `cancelar_pelada` | `pelada.status = "cancelada"; pelada.save()`. Só o organizador: `if pelada.organizador_id != usuario_id: raise ErroPermissao(...)`. |
| `criar_time` | Nova `Equipe` com a próxima letra (`regras.LETRAS[n]`), `ordem_criacao = n + 1` e `posicao_fila = n + 1` (entra no fim da fila). |
| `sortear_times` | Participações ativas sem equipe, em ordem aleatória (`random.shuffle`). Para cada uma, conte os jogadores de cada equipe e escolha com `random.choice` só entre as que têm vaga. Se nenhuma tiver vaga e ainda couber time, chame `criar_time`. Salve `x.equipe`. |
| `mover_jogador` | Checar vaga no time de destino e salvar `participacao.equipe`. Letra vazia: `equipe=None`. |

### B4. Testes (`core/tests/test_peladas.py`)

Pelo menos estes:

- criar pelada: 201, e a capacidade bate com a modalidade (futsal com 5 times = 25);
- entrar em pelada cheia: **409**;
- entrar duas vezes: **409**;
- não organizador cancelando: **403**;
- sorteio: ninguém fica num time acima do limite;
- quadra de outra modalidade: 400.

Crie os dados no próprio teste com `Usuario.objects.create_user`, `Quadra.objects.create` etc., e use `@pytest.mark.django_db`. Para logar no `Client`, use `client.force_login(usuario)`.

---

## 4. Pedro Maia: fila, resultados, reposição e clima

### P1. Dia 1: cliente da Open-Meteo (não precisa do banco)

Branch: `git checkout -b feat/fila-clima`. Crie `core/clima.py`:

```python
"""Consulta à Open-Meteo (gratuita, sem chave). Plano de integração: docs/plano de integração externa/."""

import json
import urllib.parse
import urllib.request
from datetime import timedelta

from django.core.cache import cache
from django.utils import timezone

URL_OPEN_METEO = "https://api.open-meteo.com/v1/forecast"


def horas_da_pelada(inicio, duracao_min):
    """Todas as horas cheias que a pelada toca (16:00-17:30 -> 16:00 e 17:00)."""
    fim = inicio + timedelta(minutes=duracao_min)
    hora = inicio.replace(minute=0, second=0, microsecond=0)
    horas = []
    while hora < fim:
        horas.append(hora)
        hora += timedelta(hours=1)
    return horas


def previsao_da_pelada(pelada):
    """Lista [{hora, prob, mm}] ou None (sem previsão / API fora do ar)."""
    inicio = timezone.localtime(pelada.inicio)
    dia = inicio.date().isoformat()
    chave = f"open-meteo:{pelada.quadra_id}:{dia}"
    dados = cache.get(chave)
    if dados is None:
        parametros = urllib.parse.urlencode({
            "latitude": pelada.quadra.latitude, "longitude": pelada.quadra.longitude,
            "hourly": "precipitation_probability,precipitation",
            "timezone": "America/Sao_Paulo", "start_date": dia, "end_date": dia,
        })
        try:
            with urllib.request.urlopen(f"{URL_OPEN_METEO}?{parametros}", timeout=5) as resposta:
                dados = json.load(resposta)
        except (OSError, ValueError):  # sem internet, timeout, HTTP 400 (data longe), JSON ruim
            return None
        cache.set(chave, dados, 60 * 30)  # guarda 30 min para não chamar a API a cada tela
    horario = dados.get("hourly", {})
    indice = {t: i for i, t in enumerate(horario.get("time", []))}
    resultado = []
    for hora in horas_da_pelada(inicio, pelada.duracao_min):
        i = indice.get(hora.strftime("%Y-%m-%dT%H:%M"))
        if i is None or horario["precipitation_probability"][i] is None:
            return None
        resultado.append({"hora": hora.strftime("%H:%M"),
                          "prob": horario["precipitation_probability"][i],
                          "mm": horario["precipitation"][i] or 0.0})
    return resultado
```

Entenda cada parte:

- **Timeout de 5 s:** a tela não trava se a API cair.
- **Cache de 30 min:** a lista de peladas não chama a API várias vezes. Isso atende o requisito de carregar a página em até 3 s.
- **Qualquer erro devolve `None`:** a tela mostra "sem previsão definida". A Open-Meteo só prevê 16 dias à frente; para datas depois disso ela responde 400, que também cai aqui.

**Testes sem internet** (`core/tests/test_clima.py`). Use `unittest.mock.patch("core.clima.urllib.request.urlopen")` para simular:

- uma resposta com chuva;
- um `TimeoutError`;
- uma resposta sem a hora pedida.

Teste também `horas_da_pelada` (16:00 com 90 min dá `[16:00, 17:00]`; 19:30 com 90 min dá `[19:00, 20:00]`).

### P2. Dia 1–2: rotas da API (`core/api/jogo.py`)

`GET peladas/<id>/clima/` já está pronta como exemplo. Faça as outras da lista do arquivo, chamando `services.estado_da_fila`, `services.registrar_resultado` e `services.registrar_substituicao`. Elas funcionam com o mock agora. Exemplo:

```python
@api(["POST"])
def resultado(request, pelada_id):
    try:
        gols_a, gols_b = int(request.dados["gols_time_a"]), int(request.dados["gols_time_b"])
    except (KeyError, ValueError):
        return erro("Campos obrigatórios ausentes", 400, "Informe gols_time_a e gols_time_b.")
    r = services.registrar_resultado(pelada_id, usuario_id(request), gols_a, gols_b)
    return JsonResponse({"time_a": r["a"], "time_b": r["b"], "gols_time_a": gols_a, "gols_time_b": gols_b,
                         "vencedor": r["vencedor"], "status": "finalizada"})
```

O contrato usa `PATCH partidas/{id}/resultado/`, mas no nosso fluxo a partida em andamento é sempre a dos dois primeiros da fila. Por isso ficou `POST peladas/{id}/partidas/resultado/`. **Atualize o `docs/api/api.md`** com essa rota e com a de reposição (`POST peladas/{id}/substituicoes/`).

### P3. Depois do B2 do Barbosa: fila e reposição pelo banco

Em `core/services.py`:

```python
from .models import Partida, Substituicao


def _partida_atual(pelada, equipes, fila):
    """A partida em andamento (os 2 primeiros da fila); cria se não existir."""
    partida = pelada.partidas.filter(status="em_andamento").first()
    if partida is None:
        partida = Partida.objects.create(pelada=pelada, equipe_a=equipes[fila[0]], equipe_b=equipes[fila[1]],
                                         ordem=pelada.partidas.count() + 1)
    return partida


def registrar_resultado(pelada_id, usuario_id, gols_a, gols_b):
    with transaction.atomic():
        pelada = _pelada_do_banco(pelada_id, travar=True)
        if pelada.organizador_id != usuario_id:
            raise ErroPermissao("Só o organizador pode fazer isso.")
        if pelada.status == "cancelada":
            raise ErroNegocio("Esta pelada foi cancelada.", status=409)
        equipes = {e.nome: e for e in pelada.equipes.all()}
        fila = [e.nome for e in sorted(equipes.values(), key=lambda e: e.posicao_fila)]
        if len(fila) < 2:
            raise ErroNegocio("É preciso pelo menos 2 times para jogar.")
        try:
            nova_fila, vencedor = regras.aplicar_resultado(fila, gols_a, gols_b)   # regra pronta
        except ValueError as e:
            raise ErroNegocio(str(e)) from e
        partida = _partida_atual(pelada, equipes, fila)
        teve_subs = partida.substituicoes.exists()
        partida.gols_a, partida.gols_b, partida.status = gols_a, gols_b, "finalizada"
        partida.save()          # finalizar = quem entrou de reposição "volta" ao time
        for posicao, nome in enumerate(nova_fila, start=1):
            equipes[nome].posicao_fila = posicao
        Equipe.objects.bulk_update(equipes.values(), ["posicao_fila"])
    return {"a": fila[0], "b": fila[1], "vencedor": vencedor, "teve_subs": teve_subs}
```

`registrar_substituicao` segue a mesma ideia:

- trava a pelada e confere que quem chama é o organizador;
- monta `equipes` e `fila` como acima;
- confere as regras que já estão na versão com mock (quem sai está nos 2 primeiros; quem entra passa em `regras.pode_substituir`; ninguém repetido);
- chama `Substituicao.objects.create(partida=_partida_atual(...), sai_id=sai_id, entra_id=entra_id)`.

`estado_da_fila` **não precisa mudar**: ela lê tudo pelo `obter_pelada`, que já vem do banco.

### P4. Ligar o clima nas telas

No `pelada_para_dict` (feito pelo Barbosa no B2), troque `"previsao": None` por:

```python
"previsao": clima.previsao_da_pelada(p),      # from . import clima
```

Sugestões de remarcação, em `clima_da_pelada` ou numa função nova em `core/clima.py`:

- quando o estado for `remarcar`, use as horas do mesmo dia que a API já devolveu (estão no cache);
- procure o primeiro horário **antes** da chuva e o primeiro **depois** dela (1 h de margem) em que todas as horas da pelada fiquem abaixo de 25%;
- devolva algo como `["14:00 (mesmo dia)", "19:00 (mesmo dia)"]`.

Opcional (model `Alerta`): sempre que o estado for `alerta` ou `remarcar`, crie um `Alerta` se ainda não houver um igual nas últimas horas.

### P5. Testes (`core/tests/test_fila.py`)

Pelo menos estes:

- o exemplo do README pelo banco: A×B (B perde) e depois A×C, com `posicao_fila` final A, D, B, C;
- empate: os dois vão para o fim em ordem alfabética;
- não organizador registrando resultado: **403**;
- reposição com alguém do time em jogo: recusada;
- depois do resultado, a partida fica `finalizada` com as substituições ligadas a ela;
- `GET .../clima/` com a Open-Meteo simulada fora do ar: estado `sem_previsao`.

---

## 5. Fechamento (todos juntos)

1. Procurem o que sobrou: `Select-String -Path core\*.py, web\*.py -Pattern "mock\."`. Quando nada mais usar o mock, **apaguem `core/mock.py`** e tirem o aviso "Modo demonstração" de `web/templates/web/base.html`.
2. `pytest` passando e todas as telas testadas na mão com `popular_demo`.
3. **README:** preencher as seções 4 (versões), 5 ("Endpoints principais"), 9 (variáveis do `.env`) e 10 (testes), e mudar o status para Etapa 2.
4. `docs/decisoes.md`: registrar as decisões da seção 0 deste guia.
