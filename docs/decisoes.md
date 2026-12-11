# Registro de Decisões — Futup

###  Tecnologias utilizadas


* **Decisão:** O sistema foi feito em Python com Django 6.0, banco SQLite, e a previsão do tempo vem da API Open-Meteo. O site foi publicado no PythonAnywhere.
* **Motivo:** Essas tecnologias atendem às necessidades iniciais do projeto e facilitam o desenvolvimento e os testes.
* **Alternativas consideradas:** Outras linguagens, frameworks e bancos de dados.
* **Documentos afetados:** README, arquitetura, requisitos e plano de integração externa.

### Papéis dos usuários


* **Decisão:** O usuário poderá ser organizador em uma pelada e jogador em outra. O organizador pode cancelar a pelada.
* **Motivo:** Isso permite que uma mesma pessoa organize algumas peladas e participe de outras.
* **Alternativas consideradas:** Ter um papel fixo para cada conta.
* **Documentos afetados:** Documento de Visão, casos de uso e modelo de dados.
* **Atualização (Etapa 2):** remover participantes e mudar jogadores de time ficaram de fora (ver "Corte de escopo").

### Tipos de pelada e quantidade de jogadores


* **Decisão:** O sistema terá futsal, campo sintético, futebol de campo e futevôlei. Cada time terá, respectivamente, 5, 7, 11 e 2 jogadores. Serão permitidos até 5 times por pelada, exceto no futevôlei, que poderá ter até 7.
* **Motivo:** As regras permitem organizar diferentes modalidades esportivas.
* **Alternativas consideradas:** Utilizar a mesma quantidade de jogadores e o mesmo limite de times para todas as modalidades.
* **Documentos afetados:** Requisitos, casos de uso, modelo de dados e README.

### Organização da fila de partidas


* **Decisão:** A fila começará pela ordem de criação dos times. Os dois primeiros jogarão. O vencedor continuará na partida seguinte, o perdedor irá para o final da fila e, em caso de empate, os dois times irão para o final em ordem alfabética.
* **Motivo:** A regra facilita a organização das partidas e define como os times devem se alternar.
* **Alternativas consideradas:** Sortear os confrontos a cada partida.
* **Documentos afetados:** Casos de uso, modelo de dados e requisitos funcionais.
* **Status:** Cortada na Etapa 2 (ver "Corte de escopo").

### Consulta à previsão do tempo


* **Decisão:** O sistema utilizará a API Open-Meteo para consultar a previsão do tempo. A partir de 25% de chance de chuva, será exibido um alerta. A partir de 50%, será sugerido o reagendamento. Em caso de chuva forte com pelo menos 40% de chance, também será sugerido o reagendamento.
* **Motivo:** A previsão ajuda os participantes a se prepararem e a decidirem se precisam mudar o horário da pelada.
* **Alternativas consideradas:** Não consultar o clima ou utilizar outro serviço de previsão.
* **Documentos afetados:** Requisitos, arquitetura e plano de integração externa.


### Formação dos times


* **Decisão:** Ao criar uma pelada, o organizador poderá escolher entre times sorteados e times definidos livremente. No sorteio, o sistema escolherá aleatoriamente entre os times que ainda tiverem vagas.
* **Motivo:** Isso permite que o grupo escolha como prefere organizar os participantes.
* **Alternativas consideradas:** Utilizar somente sorteio automático ou somente organização manual.
* **Documentos afetados:** Requisitos funcionais, casos de uso e modelo de dados.
* **Status:** Cortada na Etapa 2 (ver "Corte de escopo").

### Reposição de jogadores


* **Decisão:** Um jogador poderá ser substituído durante uma partida. A pessoa que entrar continuará pertencendo ao seu time original e retornará a ele após o término da partida.
* **Motivo:** Isso permite manter a partida em andamento quando alguém precisar sair.
* **Alternativas consideradas:** Interromper a partida até que o jogador retorne ou encerrar o jogo.
* **Documentos afetados:** Requisitos funcionais, casos de uso e modelo de dados.
* **Status:** Cortada na Etapa 2 (ver "Corte de escopo").

### Cadastro de quadras


* **Decisão:** Os usuários poderão cadastrar quadras com cidade, endereço e coordenadas geográficas. Cada quadra será associada a uma modalidade esportiva.
* **Motivo:** Isso facilita encontrar locais adequados para cada tipo de pelada e evita cadastros repetidos.
* **Alternativas consideradas:** Permitir apenas locais previamente cadastrados pela equipe do sistema.
* **Documentos afetados:** Requisitos, casos de uso e modelo de dados.
* **Resolvido:** uma quadra é repetida quando tem o mesmo endereço, na mesma cidade, e as coordenadas com diferença menor que 0,0005 (mais ou menos 50 metros).

### Funcionalidades da primeira versão

* **Status:** Definido
* **Decisão:** A primeira versão tem: cadastro e login, quadras, criar pelada, buscar peladas, entrar e sair da pelada, cancelar pelada, previsão do tempo e a API própria.
* **Motivo:** São as partes principais do site e cabem no prazo da disciplina.
* **Documentos afetados:** README.

### Corte de escopo (Etapa 2)

* **Decisão:** Cortamos da Etapa 2: times, fila de times, registro de resultados, reposição de vaga e remover participante.
* **Motivo:** O prazo estava curto. Essas partes valiam menos na nota e eram as mais difíceis de fazer. Preferimos entregar menos coisas, mas funcionando e testadas.
* **Alternativas consideradas:** Fazer tudo de forma incompleta.
* **Documentos afetados:** README e API (`docs/api/api.md`).

### API própria só para consulta

* **Decisão:** A API própria tem só 4 rotas, todas GET: quadras, peladas, uma pelada e o clima da pelada.
* **Motivo:** Criar e mudar coisas já é feito pelo site. Uma API só de consulta é mais simples e mais segura, porque não precisa de login.
* **Alternativas consideradas:** A API completa da Etapa 1, com cadastro, login, times e resultados.
* **Documentos afetados:** `docs/api/api.md`.

### Quando a previsão do tempo falha

* **Decisão:** Se a Open-Meteo der erro, demorar mais de 5 segundos ou a pelada for daqui a mais de 15 dias, o site mostra "Sem previsão definida".
* **Motivo:** O site não pode quebrar por causa de uma API de fora. No site publicado isso acontece às vezes, porque a Open-Meteo limita as consultas por dia.
* **Alternativas consideradas:** Mostrar uma mensagem de erro.
* **Documentos afetados:** README e plano de integração externa.

### Publicação e segurança

* **Decisão:** O site foi publicado no PythonAnywhere (plano gratuito), com HTTPS, DEBUG desligado e a chave secreta no arquivo `.env` do servidor. Usamos o Bandit (SAST) e o OWASP ZAP (DAST).
* **Motivo:** O PythonAnywhere é de graça e funciona bem com Django. O relatório está em `docs/seguranca/relatorio.md`.
* **Alternativas consideradas:** Render e Railway.
* **Documentos afetados:** README e relatório de segurança.
