# Relatório de segurança - Futup

## SAST (análise do código)

**Ferramenta:** Bandit 1.9.4
**Data:** 10/12/2026
**Quem fez:** Pedro Maia
**O que foi analisado:** as pastas `core`, `web` e `config` da branch `feat/front-django` (os testes ficaram de fora)

**Comando usado:**

    uvx bandit -r core web config -x core/tests,web/tests -f html -o docs/seguranca/bandit.html

O resultado completo está no arquivo `bandit.html`, nesta mesma pasta.

### Resultado

O Bandit analisou 657 linhas de código e achou 2 alertas:

| Alerta | Gravidade | Arquivo | O que é |
| --- | --- | --- | --- |
| B310 | Média | core/clima.py, linha 14 | Uso do `urlopen` para buscar a previsão do tempo |
| B106 | Baixa | core/management/commands/popular_demo.py, linha 40 | Senha escrita no código |

### O que a gente concluiu

**B310 (falso positivo):** o Bandit avisa que o `urlopen` pode abrir qualquer tipo de endereço, até arquivos do computador. No nosso código, o endereço sempre começa com `https://api.open-meteo.com`, e o usuário só muda a latitude, a longitude e a data. Então não tem como alguém usar isso para abrir outra coisa. Por isso não mudamos nada.

**B106 (risco aceito):** a senha `futup123` é das contas de teste criadas pelo comando `popular_demo`. O professor pediu contas de teste para conseguir avaliar o site. Essa senha não é usada em nenhum outro lugar, e as contas de teste não são de administrador. Por isso deixamos assim.

### Correções

Não precisou corrigir nada, porque nenhum alerta era um problema de verdade.


## DAST (análise do site rodando)

**Ferramenta:** OWASP ZAP versão 2.17.1
**Data:** 10/12/2026, primeiro teste das 20h35 às 20h52 (duração: 17 minutos); nova verificação das 21h08 as 21h21
**Quem fez:** João Maia
**Alvo:** https://jmaia.pythonanywhere.com (site do nosso grupo)
**Código analisado:** branch `feat/front-django`, commit `fe0e86c` (primeiro teste) e `ea63855` (nova verificação)
**Configuração:** Automated Scan, com o spider tradicional, sem o ajax spider



O resultado completo está nos arquivos `zap-antes.html` e `zap-depois.html`, nesta mesma pasta.

### Resultado do primeiro teste

O ZAP achou 7 alertas:

| Alerta | Gravidade | O que é |
| --- | --- | --- |
| Content Security Policy (CSP) Header Not Set | Média | O site não dizia ao navegador de onde ele pode carregar scripts e estilos |
| Cookie No HttpOnly Flag | Baixa | O cookie `csrftoken` podia ser lido por JavaScript |
| Strict-Transport-Security Header Not Set | Baixa | O site não mandava o navegador usar sempre HTTPS (HSTS) |
| X-Content-Type-Options Header Missing | Baixa | Faltava um cabeçalho de segurança |
| Re-examine Cache-control Directives | Informativo | Aviso sobre cache das páginas |
| Session Management Response Identified | Informativo | O ZAP só avisa que achou o cookie de login |
| User Controllable HTML Element Attribute (Potential XSS) | Informativo | O texto da busca aparece de volta no campo de busca |

### Correções

No `config/settings.py`:

- ligamos o CSP, para o site só aceitar conteúdo dele mesmo;
- marcamos o cookie `csrftoken` como HttpOnly;
- ligamos o HSTS no site publicado.

Também tiramos a janelinha de confirmação do botão "Cancelar pelada", porque ela usava um script dentro do HTML e o CSP bloqueia isso.

### Nova verificação

Rodamos o ZAP de novo, com as mesmas opções, depois de publicar as correções. Ficaram 6 alertas:

- **Sumiram:** "CSP Header Not Set" e "Cookie No HttpOnly Flag". Foram corrigidos.
- **HSTS e X-Content-Type-Options:** agora só aparecem no arquivo de CSS (`/static/web/css/futup.css`). Esse arquivo é entregue direto pelo PythonAnywhere, não pelo Django, então nossas configurações não chegam nele. As páginas do site já mandam esses cabeçalhos. Como é só um arquivo de estilo, sem dados de ninguém, aceitamos o risco.
- **CSP: Failure to Define Directive with No Fallback:** é um alerta novo e mais fraco. Ele aparece porque agora o site tem CSP, e o ZAP pede mais algumas regras dentro dele. Deixamos como melhoria para depois.
- **Os 3 informativos continuam:** não são falhas. O de XSS é um falso positivo, porque o Django escapa o texto da busca sozinho, então não dá para colocar código nela.

## Configuração de produção

O que deixamos configurado no site publicado:

- **HTTPS:** o site só abre com HTTPS (opção "Force HTTPS" do PythonAnywhere) e manda o HSTS.
- **DEBUG desligado:** os erros não mostram o código do site para quem está usando.
- **Chave secreta e configurações fora do código:** ficam no arquivo `.env` do servidor, que não vai para o GitHub. No repositório só tem o `.env.example`, sem valores de verdade.
- **ALLOWED_HOSTS e CSRF_TRUSTED_ORIGINS:** aceitam só o endereço `jmaia.pythonanywhere.com`.
- **Cookies:** os cookies de login e do CSRF só andam por HTTPS, e o do CSRF não pode ser lido por JavaScript.

## Resumo

| Teste | Alertas | Corrigidos | Falso positivo | Risco aceito |
| --- | --- | --- | --- | --- |
| SAST (Bandit) | 2 | 0 | 1 | 1 |
| DAST (ZAP) | 7 | 3 | 1 | 1 (cabeçalhos no arquivo de CSS) |

No DAST, os 2 alertas que sobram são informativos e não são falhas. O alerta novo de CSP ficou como melhoria para depois.
