# Futup

[![Status](https://img.shields.io/badge/status-entregue-green)]()
[![Versão](https://img.shields.io/badge/versão-1.0.0-blue)]()
[![Licença](https://img.shields.io/badge/licença-acadêmica-lightgrey)]()

**Instituição:** Ceub  
**Curso:** Ciência da Computação  
**Disciplina:** Desenvolvimento Web  
**Turma / Semestre:** 2026.4  
**Professor(a):** Felippe Pires Ferreira  
**Status do projeto:** Etapa 2 (entregue)  
**Repositório:** https://github.com/JoaoMaiareis/Futup  
**Site publicado:** https://jmaia.pythonanywhere.com  

---

## Sumário

- [1. Descrição do projeto](#1-descrição-do-projeto)
- [2. Funcionalidades](#2-funcionalidades)
- [3. Demonstração](#3-demonstração)
- [4. Tecnologias utilizadas](#4-tecnologias-utilizadas)
- [5. Arquitetura](#5-arquitetura)
- [6. Organização dos diretórios](#6-organização-dos-diretórios)
- [7. Participantes](#7-participantes)
- [8. Como executar](#8-como-executar)
- [9. Configuração](#9-configuração)
- [10. Testes](#10-testes)
- [11. Uso de inteligência artificial](#11-uso-de-inteligência-artificial)
- [12. Contribuição e fluxo de trabalho](#12-contribuição-e-fluxo-de-trabalho)
- [13. Histórico de versões](#13-histórico-de-versões)
- [14. Limitações e próximos passos](#14-limitações-e-próximos-passos)
- [15. Licença, referências e contato](#15-licença-referências-e-contato)

---

## 1. Descrição do projeto

O **Futup** é um site para organizar peladas: jogos entre amigos de futsal, futebol society, futebol de campo e futevôlei.

O problema é que sempre falta gente para jogar e falta organização. Quem monta a pelada tem que chamar as pessoas uma por uma, ver quem confirmou e ainda torcer para não chover. No Futup, o organizador cria a pelada, as pessoas entram nas vagas e o site mostra a previsão do tempo, avisando quando tem risco de chuva.

Uma pessoa pode organizar algumas peladas e jogar em outras. Todas as peladas são públicas, e as quadras são cadastradas pelos próprios usuários.

### Objetivos

- **Objetivo geral:** fazer um site que ajude a organizar peladas, completar as vagas e lidar com o clima.
- **Objetivos específicos:**
  - cadastro e login de usuários;
  - criar peladas e entrar nelas enquanto tiver vaga;
  - cadastrar quadras sem repetir;
  - buscar peladas por nome, tipo, cidade e data;
  - mostrar a previsão do tempo e avisar quando pode chover.

### Público-alvo

- Pessoas que organizam peladas e precisam completar as vagas
- Pessoas que querem encontrar uma pelada para jogar

---

## 2. Funcionalidades

| Funcionalidade | O que faz | Status |
| --- | --- | --- |
| Cadastro e login | Criar conta, entrar e sair. Só quem está logado entra em uma pelada | Pronta |
| Quadras | Ver as quadras e cadastrar uma nova. O site não deixa cadastrar a mesma quadra duas vezes | Pronta |
| Criar pelada | O organizador escolhe o título, o tipo, a quadra, a data, a duração e quantos times | Pronta |
| Encontrar peladas (busca) | Buscar pelo nome e filtrar por tipo, cidade, data e "só com vagas" | Pronta |
| Entrar e sair da pelada | A pessoa entra se tiver vaga. Quando lota, a pelada aparece como "cheia" | Pronta |
| Cancelar pelada | Só o organizador pode cancelar | Pronta |
| Previsão do tempo | Busca a previsão na Open-Meteo e avisa se tem risco de chuva | Pronta |
| Visão geral e perfil | Mostra quantas peladas a pessoa organiza e joga, e as próximas peladas dela | Pronta |
| API própria | 4 rotas em JSON para consultar quadras, peladas e o clima ([`docs/api/api.md`](docs/api/api.md)) | Pronta |
| Times e fila de times | Montar os times e controlar quem joga e quem espera | Cortada (ver [`docs/decisoes.md`](docs/decisoes.md)) |
| Reposição de vaga | Trocar quem sai no meio do jogo | Cortada |
| Remover participante | O organizador tirar alguém da pelada | Cortada |

### Regras de negócio

**Tipos de pelada e vagas**

| Tipo | Jogadores por time | Máximo de times |
| --- | --- | --- |
| Futsal | 5 | 5 |
| Campo sintético | 7 | 5 |
| Futebol de campo | 11 | 5 |
| Futevôlei | 2 | 7 |

- As vagas são de pessoas: vagas = número de times × jogadores por time.
- Uma pelada tem no mínimo 2 times.
- Quando todas as vagas são preenchidas, a pelada aparece como **"cheia"**.
- A data da pelada tem que ser no futuro.
- A quadra tem que ser do mesmo tipo da pelada.
- Só o organizador pode cancelar a pelada.

**Quadras**

- Cada quadra serve para um tipo de pelada.
- Uma quadra é repetida quando tem o mesmo endereço, na mesma cidade, e as coordenadas quase iguais (diferença menor que 0,0005, mais ou menos 50 metros).

**Clima e chuva**

O site olha a previsão de cada hora da pelada, do começo ao fim.

| Situação | Quando acontece |
| --- | --- |
| **Sem chuva** | Chance de chuva menor que 25% em todas as horas |
| **Alerta de chuva** | Chance de chuva de 25% ou mais em alguma hora |
| **Sugestão de remarcar** | Chance de chuva de 50% ou mais em alguma hora |
| **Sugestão de remarcar (chuva forte)** | Chuva de 7,6 mm/h ou mais com chance de 40% ou mais |
| **Sem previsão definida** | A pelada é daqui a mais de 15 dias, ou a Open-Meteo não respondeu |

Escala de chuva usada:

| Intensidade | Volume |
| --- | --- |
| Fraca | menos de 2,5 mm/h |
| Moderada | de 2,5 mm/h até menos de 7,6 mm/h |
| Forte | 7,6 mm/h ou mais |

### Requisitos não funcionais

- Usabilidade: O sistema deverá possuir uma interface simples e fácil de utilizar.
- Segurança: O sistema deverá proteger os dados dos usuários e exigir autenticação para acessar funcionalidades restritas.
- Desempenho: As páginas principais deverão carregar em até 3 segundos em condições normais de uso.
- Compatibilidade: O sistema deverá funcionar nos principais navegadores modernos.
- Manutenibilidade: O código deverá ser organizado para facilitar correções e melhorias.
- Confiabilidade: O sistema deverá validar os dados informados e tratar erros sem interromper indevidamente seu funcionamento.
- Tecnologias: O sistema deverá ser desenvolvido utilizando Python e Django.
- Integração: Se a API meteorológica estiver indisponível, o sistema deverá informar que não foi possível consultar a previsão.
- Banco de dados: O sistema deverá utilizar SQLite no ambiente inicial de desenvolvimento.
- RNF10 — Proteção de dados: Senhas, credenciais e arquivos de configuração sensíveis não deverão ser publicados no repositório.


---

## 3. Demonstração

- **Site publicado:** https://jmaia.pythonanywhere.com
- **Conta de teste:** `pedro.maia@email.com`, senha `futup123`
- **Protótipo no Figma:** https://www.figma.com/board/mPZ5qZhbOVwgsdgxSfPF7L/Futup_Prototipo_Telas?node-id=5-453&t=f6oc1rOYlW349H1y-1

---

## 4. Tecnologias utilizadas

| Parte | Tecnologia | Versão |
| --- | --- | --- |
| Linguagem | Python | 3.14 (no servidor: 3.13) |
| Backend | Django | 6.0 |
| Frontend | HTML e CSS (templates do Django) | — |
| Banco de dados | SQLite | o que vem com o Python |
| API externa | Open-Meteo (previsão do tempo) | v1 |
| Testes | pytest e pytest-django | 9.2 e 4.14 |
| Segurança | Bandit (SAST) e OWASP ZAP (DAST) | 1.9.4 e 2.17.1 |
| Hospedagem | PythonAnywhere | plano gratuito |
| Outras ferramentas | Git, GitHub, VS Code | — |

---

## 5. Arquitetura

O projeto tem duas partes (apps do Django):

- **`core`:** os modelos (`Quadra` e `Pelada`), as regras do clima (`regras.py`), a busca da previsão na Open-Meteo (`clima.py`) e a API própria.
- **`web`:** as telas do site (views, formulários e templates).

```text
[Usuário] → [Telas do site (web)] → [Django] → [Banco SQLite]
                                        ↓
                                  [API Open-Meteo]

[Outro sistema] → [API própria /api/v1/ (core)] → [Banco SQLite]
```

**Decisões importantes:**

- A previsão do tempo vem da **Open-Meteo**, que é de graça e não precisa de chave.
- Se a Open-Meteo der erro ou demorar mais de 5 segundos, o site mostra "Sem previsão definida" e continua funcionando.
- O usuário é o `User` padrão do Django: o e-mail é usado como nome de usuário.

### Endpoints principais

| Rota | O que mostra |
| --- | --- |
| `GET /api/v1/quadras/` | Lista de quadras |
| `GET /api/v1/peladas/` | Lista das próximas peladas |
| `GET /api/v1/peladas/<id>/` | Uma pelada |
| `GET /api/v1/peladas/<id>/clima/` | A previsão do tempo da pelada |

Mais detalhes em [`docs/api/api.md`](docs/api/api.md).

---

## 6. Organização dos diretórios

```text
.
├── README.md
├── manage.py
├── requirements.txt
├── .env.example          modelo das configurações (sem segredos)
├── config/               configurações do Django (settings, urls, wsgi)
├── core/                 modelos, regras do clima, Open-Meteo e API própria
│   ├── management/commands/popular_demo.py   cria os dados de exemplo
│   └── tests/
├── web/                  telas do site
│   ├── templates/web/
│   ├── static/web/css/futup.css
│   └── tests/
└── docs/
    ├── decisoes.md
    ├── api/api.md
    ├── seguranca/        relatório do SAST e do DAST
    ├── modelagem/        arquitetura, banco de dados, casos de uso e classes (PDF)
    ├── planejamento/
    ├── plano de integração externa/
    ├── prototipo/figma.md
    └── visao/visao.md
```

| Pasta / arquivo | Para que serve |
| --- | --- |
| `config/` | Configurações do Django |
| `core/` | Modelos, regras de negócio, Open-Meteo e API própria |
| `web/` | Telas, formulários e CSS do site |
| `docs/decisoes.md` | Decisões que o grupo tomou, inclusive o que foi cortado |
| `docs/api/api.md` | Como usar a API própria |
| `docs/seguranca/` | Relatório de segurança (Bandit e ZAP) |
| `docs/modelagem/` | Diagramas da Etapa 1 |

---

## 7. Participantes

| Nome | Matrícula | Função no projeto |
| --- | --- | --- |
| Joao Maia Reis      | 22503526      | Desenvolvedor |
| Pedro Maia Reis     | 22503381      | Desenvolvedor |
| Pedro Barbosa Souza | 22503939      | Desenvolvedor |

**Professor(a) responsável:** Felippe Pires Ferreira

---

## 8. Como executar

> O site usa um banco SQLite. O comando `popular_demo` coloca dados de exemplo no banco: 20 usuários, 6 quadras e 6 peladas.

### Pré-requisitos

- Git
- Python 3.14 (ou [uv](https://docs.astral.sh/uv/), que baixa o Python sozinho)

### Instalação e execução

```bash
# 1. Clonar o repositório
git clone https://github.com/JoaoMaiareis/Futup
cd futup

# 2. Criar o ambiente e instalar dependências
uv venv --python 3.14 .venv
uv pip install --python .venv -r requirements.txt
# (sem uv: python -m venv .venv && .venv\Scripts\pip install -r requirements.txt)

# 3. Configurar variáveis de ambiente
cp .env.example .env
# para rodar no computador, não precisa mudar nada no .env

# 4. Executar a aplicação
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py popular_demo
.venv\Scripts\python manage.py runserver
```

**Acesso local:** http://127.0.0.1:8000/. Conta de teste: `pedro.maia@email.com`, senha `futup123` (todos os usuários de exemplo usam essa senha).

**API:** http://127.0.0.1:8000/api/v1/peladas/ (veja [`docs/api/api.md`](docs/api/api.md)).

**Testes:** `.venv\Scripts\python -m pytest`

### Implantação

- **Onde está publicado:** PythonAnywhere
- **Link do site:** https://jmaia.pythonanywhere.com
- **Conta de teste:** pedro.maia@email.com, senha futup123

**Sobre a previsão do tempo no site publicado:** às vezes aparece "Sem previsão definida". Isso acontece porque o PythonAnywhere usa a mesma conexão de internet para muitos sites, e a Open-Meteo tem um limite de consultas por dia para cada conexão. Quando o limite acaba, a Open-Meteo recusa a consulta e o Futup mostra "Sem previsão definida" em vez de dar erro. Rodando o projeto no computador, a previsão aparece normalmente.

---

## 9. Configuração

As configurações ficam no arquivo `.env`, que não vai para o GitHub. O modelo é o `.env.example`.

| Variável | Obrigatória | Para que serve | Exemplo |
| --- | --- | --- | --- |
| `DJANGO_SECRET_KEY` | Sim, no servidor | Chave secreta do Django | uma chave aleatória |
| `DJANGO_DEBUG` | Não | `1` mostra os erros (computador), `0` esconde (servidor) | `0` |
| `DJANGO_ALLOWED_HOSTS` | Sim, no servidor | Endereços que podem abrir o site | `jmaia.pythonanywhere.com` |
| `DJANGO_CSRF_TRUSTED_ORIGINS` | Sim, no servidor | Endereços que podem mandar formulários | `https://jmaia.pythonanywhere.com` |

Senhas e chaves de verdade ficam só no `.env` do servidor, nunca no código.

---

## 10. Testes

São 44 testes automáticos. Para rodar:

```bash
.venv\Scripts\python -m pytest
```

| Arquivo | O que testa |
| --- | --- |
| `core/tests/test_regras.py` | As regras de chuva (sem chuva, alerta, remarcar, sem previsão) |
| `core/tests/test_clima.py` | A busca na Open-Meteo, inclusive quando ela dá erro |
| `core/tests/test_api.py` | As 4 rotas da API, o erro 404 e o erro 405 |
| `web/tests/test_telas.py` | As telas: login, cadastro, criar pelada, entrar, sair, cancelar e quadras |

Nos testes, a Open-Meteo é simulada, então eles funcionam sem internet.

**Cobertura:** não medida.

---

## 11. Uso de inteligência artificial

Este repositório segue a política de uso de IA da disciplina (semáforo pedagógico):

![Política de uso de IA — semáforo](images/semaforo.png)

| Situação | Significado |
| --- | --- |
| **Vermelho — uso proibido** | Atividades de autonomia intelectual (ex.: provas presenciais sem consulta). |
| **Amarelo — uso limitado** | IA pode ser ferramenta auxiliar, desde que haja declaração de uso. |
| **Verde — uso permitido** | Uso livre ao longo da atividade acadêmica. |

### Declaração de uso

- **Houve uso de IA neste projeto?** Sim
- **Ferramentas utilizadas:** Claude (Anthropic), chat gpt e gemini
- **Finalidade:** apoio na discussão das regras de negócio, na escrita dos documentos e na programação (ajuda para escrever e corrigir código, configurar a publicação e entender os resultados do Bandit e do ZAP)
- **O que NÃO foi delegado à IA:** escolha do tema, decisões finais sobre as regras, o que cortar do projeto, os testes da API Open-Meteo e a revisão do que foi entregue

---

## 12. Contribuição e fluxo de trabalho

### Branches

- `main` — versão estável para avaliação
- `develop` — integração do grupo *(opcional)*
- `feat/[nome]` — nova funcionalidade
- `fix/[nome]` — correção de defeito
- `docs/[nome]` — alterações só de documentação

### Commits

Use mensagens curtas e no imperativo, por exemplo:

- `feat: adiciona cadastro de peladas`
- `fix: corrige validação de data`
- `docs: atualiza instruções de execução`

### Passos sugeridos

1. Criar uma branch a partir de `main`.
2. Implementar e testar localmente.
3. Abrir um *pull request* para revisão do grupo.
4. Só então integrar à branch principal.


---

## 13. Histórico de versões

| Versão | Data | Descrição |
| --- | --- | --- |
| `1.0.0` | 2026-12-10 | Etapa 2: site funcionando, API própria, clima, publicação e relatório de segurança |
| `0.1.0` | 2026-10-08 | Documentação e arquitetura (Etapa 1) |
| `0.0.1` | 2026-10-04 | Estrutura inicial do repositório |

---

## 14. Limitações e próximos passos

### Problemas conhecidos

- No site publicado, a previsão às vezes aparece como "Sem previsão definida", porque a Open-Meteo limita as consultas por dia (ver "Implantação").
- Times, fila de times, reposição de vaga e remover participante foram cortados por causa do prazo.
- Ao cancelar uma pelada, o site não pede confirmação.

### Roadmap

- [x] Definição do tema, do problema e das regras de negócio
- [x] Documentação e arquitetura (Etapa 1)
- [x] Site em Python + Django (Etapa 2)
- [x] Publicação no PythonAnywhere
- [x] Análises SAST (Bandit) e DAST (OWASP ZAP)
- [ ] Apresentação final
- [ ] Depois: times e fila de times

---

## 15. Licença, referências e contato

**Licença:** uso exclusivamente acadêmico

Este material destina-se a fins educacionais. Verifique com a disciplina se o código pode ser reutilizado fora do curso.

### Documentação complementar

- Decisões do projeto: [`docs/decisoes.md`](docs/decisoes.md)
- API própria: [`docs/api/api.md`](docs/api/api.md)
- Relatório de segurança: [`docs/seguranca/relatorio.md`](docs/seguranca/relatorio.md)
- Arquitetura: [`docs/modelagem/arquitetura/Arquitetura_do_Sistema_Futup.pdf`](docs/modelagem/arquitetura/Arquitetura_do_Sistema_Futup.pdf)
- Modelo de dados: [`docs/modelagem/banco-de-dados/Modelo_de_Dados_Futup.pdf`](docs/modelagem/banco-de-dados/Modelo_de_Dados_Futup.pdf)
- Casos de uso: [`docs/modelagem/casos-de-uso/Casos_de_Uso_Futup_2.0.pdf`](docs/modelagem/casos-de-uso/Casos_de_Uso_Futup_2.0.pdf)
- Diagrama de classes: [`docs/modelagem/classes/diagrama-de-classes.pdf`](docs/modelagem/classes/diagrama-de-classes.pdf)

### Referências

- Open-Meteo. Documentação da API de previsão do tempo: https://open-meteo.com/en/docs
- Brasil Escola e Wikipedia. Classificação da intensidade da chuva (mm/h), usada como referência para a escala do projeto.

### Contato

Dúvidas sobre o projeto contatar: na sala de aula (grande chances de n olharmos o gmail): pedro.maiaires@sempreceub.com


