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

**Ferramenta:** OWASP ZAP versão ___
**Data:** 10/12/2026, das 20h 35m as 20h 52m (duração: 17 minutos)
**Quem fez:** João Maia
**Alvo:** https://jmaia.pythonanywhere.com (site do nosso grupo)
**Código analisado:** branch `feat/front-django`, commit `___`
**Configuração:** Automated Scan, com o spider tradicional, sem o ajax spider

O resultado completo está no arquivo `zap-antes.html`, nesta mesma pasta.

### Resultado

(preencher depois do teste)