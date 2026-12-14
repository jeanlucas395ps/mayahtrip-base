# PRD — App MayahTrip

> Product Requirements Document do **app do viajante** (Flutter: iOS, Android, web e macOS).
>
> Status: **rascunho**. Primeira versão em 30 nov 2026. Atualizado em 1 dez 2026 com o grill (ADR `0003`), o ADR `0002` e o site da mesma conta. Na mesma data, segunda passagem: biometria, termos, capa do perfil, usuário, mapa de países visitados e imagem de lugar sem foto.
>
> Derivado de `BUSINESS/BUSINESS.md`, dos arquivos `00`–`35`, de `ARCHITECTURE.md` e de `WEB/WEB.md`. Onde um arquivo numerado ainda descreve a regra antiga, vale o que este PRD marca como mais novo, e o arquivo numerado precisa ser alinhado.
>
> Este PRD é o contrato de produto do app: problema, público, escopo e regras que valem para todas as telas. O comportamento de cada tela continua nos arquivos numerados de `BUSINESS/`. Onde os dois divergirem, o arquivo numerado ganha. Nada marcado **`A DEFINIR`** neste documento ou em `BUSINESS/` deve ser implementado por suposição.

## 1. Problema

Planejar uma viagem hoje espalha o viajante entre mapas, planilhas de gasto, listas de mala, PDFs de reserva e vídeos de quem já foi. O grupo não vê a mesma versão do roteiro, o acerto de contas fica para depois, e o documento some quando a internet some.

O MayahTrip existe para **planejar e viver a viagem em um só lugar**: criar a viagem em poucos toques, descobrir lugares por quem já foi, e organizar roteiro, gastos, mala, compras e documentos com quem viaja junto.

Slogan da abertura: “Sua viagem, *inteira*, num só lugar.” Slogan do login: “Planeje menos. *Viaje mais.*”

## 2. Para quem

Viajantes a lazer, sozinhos, em casal, em família ou com amigos. O usuário de referência do protótipo é brasileiro morando em Lisboa.

| Papel | O que faz | Restrição |
| --- | --- | --- |
| Visitante (convidado) | Explora Início, busca, feed e página do lugar sem conta | Não cria viagem, não gasta, não curte, não comenta, não segue, não publica, não abre Perfil. Cada tentativa abre o convite para criar conta |
| Dono da conta | Entra com Google ou e-mail e senha; cria viagens; publica; configura perfil, idioma, moeda e aparência | Compra do PRO não acontece no app |
| Dono da viagem | Vê e edita tudo; convida, altera papel e remove pessoas | Um por viagem: quem criou |
| Viajante supremo | Vê e edita roteiro, gastos e documentos; convida e exclui | Papel escolhido no convite |
| Viajante experiente | Vê e edita roteiro e gastos | Não convida nem exclui. Documento: vê só o que for compartilhado ou de sua autoria |
| Assistente júnior de viagem | Só visualiza o roteiro | Não vê gastos; não edita o roteiro. Documento: mesma regra de visibilidade da ACL |

O papel é escolhido no convite e pode ser alterado depois. A matriz de `BUSINESS.md` §4.3 continua valendo para roteiro, gastos, convite e exclusão. Para documento, a regra mais nova é a ACL do grill (ver §6.4): a aba não é mais exclusiva de Dono e Viajante supremo. `BUSINESS/25` já registra a ACL; §4.3 ainda diz que experiente e júnior não veem documentos e precisa ser alinhado. Permissões de convidar e remover para supremo e experiente continuam `A DEFINIR` em `26`.

Quem opera o catálogo, a moderação e os planos é o painel, fora deste PRD. Quem assina o PRO é o site de planos, fora deste PRD.

## 3. Resultado que o produto entrega

Uma pessoa com conta consegue, no app:

1. Entrar (ou continuar a sessão) e cair no Início.
2. Criar uma viagem em quatro passos: destino, datas ou duração, quem vai, e como o roteiro começa. A geração chega em partes; um roteiro parcial não é descartado.
3. Ver no Início até três viagens que estão acontecendo ou ainda vão acontecer, e o restante na Carteira.
4. Ver, reordenar e completar o roteiro em lista, abrir o dia no mapa do aparelho, e levar um lugar do feed ou da busca para um dia.
5. Lançar um gasto, ver a divisão do grupo e acertar saldos. Sem internet no celular, o gasto, a parada marcada como feita e a mala entram numa fila e sincronizam depois.
6. Guardar documentos da viagem, privados ou compartilhados, e abri-los sem internet.
7. Convidar quem viaja junto, com um papel, e receber o aviso no app e no push.
8. Descobrir lugares em vídeo, com “Para você” ordenado pelos sinais da própria conta, e publicar uma avaliação pública.
9. Tirar uma dúvida com a Maya e, se quiser, seguir o atalho que ela abre. A Maya não grava nada sozinha. Free e PRO têm cota diária.
10. Ver o nome do plano no Perfil e abrir o site no navegador para assinar ou gerenciar. O app não cobra.

O app fala só com a API. Não chama Google, OpenAI, Asaas, SMTP nem a cobrança da loja.

## 4. Princípios

| Princípio | Como se reconhece |
| --- | --- |
| Poucos toques | Assistente de viagem em 4 passos. Gasto lançado num único painel. |
| Comunidade antes da IA | Feed, dicas e roteiros de quem foi. A Maya fica num balão de dúvidas. |
| Nada se perde | Ação destrutiva oferece Desfazer no aviso por 3,2 s. |
| Tudo editável | Datas, pessoas, roteiro e gastos podem mudar depois. |
| Offline para o essencial | Documento da viagem abre sem internet. |

## 5. Escopo

Dentro deste PRD: as telas `00`–`35` do app.

| Área | O que o viajante consegue fazer | Fonte |
| --- | --- | --- |
| Entrada | Abertura, login Google ou e-mail, Face ID ou digital no celular, cadastro com verificação, termos e política, recuperar senha, explorar como convidado | `00`–`04`, spec `046` |
| Início | Saudação, busca, atalho de nova viagem, até 3 viagens acontecendo ou próximas, lugares mais curtidos da semana | `05`, spec `104`, `07` |
| Descoberta | Busca, página do lugar, imagem da categoria quando não há foto, feed vertical (Seguindo, Para você, Próximas viagens, Salvos), curtir, comentar, salvar, inserir no roteiro | `07`–`11` |
| Publicar | Avaliar parada com mídia, nota e legenda; gerir publicações, mídias e menções | `12`, `29` |
| Viagem | Ações rápidas, assistente de 4 passos, carteira, capa e abas, roteiro em lista, mapa e otimização, detalhe e inclusão de parada | `13`–`20` |
| Grupo | Gastos com divisão igual, mala compartilhada, lista de compras, documentos com ACL e links offline | `21`–`25`, grill `0003` |
| Pessoas da viagem | Convidar por e-mail, papel, viagem privada ou pública, clonar roteiro público | `26` |
| Maya | Dúvidas e atalhos que só abrem telas | `27` |
| Conta | Perfil com capa, plano (só o nome e o botão que abre o site), social (seguir, silenciar, bloquear, denunciar), mapa “onde já estive”, aparência, editar perfil (usuário único), idioma e moeda | `28`–`35`, `WEB/01` |
| Avisos | Central no app sempre. Push por FCM no celular, no mínimo convite, roteiro pronto e gasto | `06`, ADR `0002`, grill `0003` |
| Mesma conta no site | Resumo da jornada (viagens, países, cidades, mapa) e gestão do plano. Sem roteiro, feed, gasto nem conversa com a Maya | site `mayahtrip-web`; `WEB/` ainda descreve só o plano |

Fora deste PRD, e fora do app:

- Chat entre usuários.
- Selos “Explorador” e “verificado”.
- Galeria de fotos da viagem (no lugar dela está a lista de compras).
- Maya gravando viagem, gasto ou roteiro.
- Cobrança, assinatura, cartão e faturas (site de planos + Asaas, via API).
- Preço e features do PRO no app (o app não mostra preço; o valor vem do seed de HML e é gravado no painel).
- Operação interna: catálogo, moderação, denúncias, planos (painel).
- Cobrança dentro da loja (App Store e Google Play).
- Preferência de notificação por tipo e push no navegador, neste ciclo.
- Menções, álbum “minhas mídias” e perfil privado com pedido de seguir, neste ciclo. Continuam no produto em `29`–`31`; o grill tirou do ciclo que vai a produção.

## 6. Jornadas

### 6.1 Conhecer sem conta

Login → “Explorar como convidado” → Início com a faixa “Você está como convidado”. Carteira vazia. Perfil e qualquer ação que grava dados abrem a folha “Crie sua conta para {motivo}”, com Google, e-mail, ou “Continuar explorando”.

### 6.2 Criar a viagem

Início, Carteira, ações rápidas, boas-vindas ou Maya abrem o assistente.

1. Pelo menos uma cidade. A ordem de escolha é a ordem dos destinos.
2. Datas (ida e volta; dias passados desligados) ou “Ainda não sei” (1 a 30 dias). Sem data, a viagem nasce **Rascunho**.
3. Quem vai: Sozinho, Casal (padrão), Família ou Amigos, com adultos (1–10) e crianças (0–10). E-mail de quem vai junto é opcional.
4. Como começar: roteiro sugerido (interesses e ritmo), roteiro da comunidade, ou do zero.

Mais de 14 dias: sugerido e comunidade ficam desligados; a viagem começa com os dias livres.

Quem cria é o Dono. A geração real do roteiro é assíncrona e avisa por notificação (app + push). Ritmo Tranquilo limita a 3 paradas por dia. Tudo continua editável.

### 6.3 Viver o roteiro

A carteira lista as viagens. O Início mostra no máximo **3** viagens com status *acontecendo agora* ou *próxima*, da data de início mais próxima para a mais distante. Rascunho e concluída não entram nesse bloco. Com quatro ou mais, a quarta em diante só aparece na Carteira, pelo link “Todas”. Sem nenhuma elegível, o bloco some. O título é “Sua viagem agora” se alguma das três estiver acontecendo; senão, “Sua próxima viagem”. `05-inicio.md` ainda descreve um cartão só; o app já corta em 3 (spec `104`).

O cartão mostra o status:

| Status | Quando | Selo |
| --- | --- | --- |
| Rascunho | Tem duração e não tem data | “Rascunho” |
| Próxima | Início no futuro | “Em N dias” |
| Acontecendo agora | Hoje está entre o primeiro e o último dia | “Acontecendo agora” |
| Concluída | O último dia já passou | “Concluída” |

Dentro da viagem: capa, informações e abas. A lista deixa reordenar e remover parada com Desfazer. O mapa do dia abre o aplicativo de mapas do aparelho (URL do Google Maps). Sem coordenada, o app avisa e não quebra. Um lugar do feed, da busca ou da página entra num dia pelo fluxo “inserir no roteiro”. Assistente júnior não insere.

A geração do roteiro não espera um worker Kafka dedicado para ir ao ar. O viajante vê o progresso: o nome chega primeiro e o detalhe, item a item, por SSE (com polling se o stream cair). O que já chegou permanece se a geração falhar. Aos 90 segundos o job fecha como parcial e cada item que faltou pode ser tentado de novo.

### 6.4 Acertar o grupo

Na aba de gastos, o grupo vê o total, o quanto do orçamento foi usado, o saldo entre as pessoas e o recorte pelas 10 categorias. O gasto novo diz quem pagou e com quem divide, em partes iguais. O valor fica guardado na moeda do lançamento e aparece na moeda de exibição, pelo câmbio do dia. “Acertar” zera o saldo e não entra no total. Gasto lançado por outra pessoa avisa quem participa da divisão. Assistente júnior não vê a aba.

Mala e compras são da viagem, compartilhadas. No celular, a leitura da viagem, do roteiro e dos gastos fica em cache. Gasto novo, parada marcada como feita e item da mala entram numa fila e sobem quando a rede volta. No navegador não há essa base local: o app diz que está indisponível.

Documento (foto, PDF ou link) abre sem internet. Qualquer participante envia, no máximo 10 arquivos por pessoa por viagem. No envio, a pergunta é se todos veem; o padrão é **não**. Privado: só quem enviou vê e apaga (o Dono não vê o privado de outra pessoa). Compartilhado: todos veem; apagam quem enviou, o Dono ou o Viajante supremo. Passageiro pode ser criança; não existe perfil de criança. Júnior é permissão baixa, não faixa de idade.

### 6.5 Descobrir e devolver para a comunidade

O Explorar é um vídeo por tela. “Para você” é o padrão. A ordem usa, nos últimos 18 meses quando couber: cidades das viagens atuais e próximas (peso alto), cidades já visitadas (peso médio), lugares e categorias curtidos, salvos ou presentes no roteiro, e buscas recentes. O desempate é o engajamento recente do post. Sem sinal bastante, a ordem é cronológica. “Próximas viagens” mostra posts das cidades das viagens futuras. “+ Roteiro” no cartão do lugar abre a inserção.

Publicar exige nota de 1 a 5 e pelo menos uma mídia, no máximo dez, foto ou vídeo, no fluxo de câmera ou galeria. A avaliação é sempre pública. Se a parada ainda não está feita, o app pergunta “Marcar como feita?” com sim como padrão. Pelo botão **+**, “Publicar vídeo ou review” sem uma parada aberta pede primeiro a escolha do lugar. `13-acoes-rapidas.md` ainda marca essa escolha como `A DEFINIR`. Bloqueio é mútuo e silencioso: some post, comentário e curtida de quem foi bloqueado. Silenciar só tira os posts do feed de quem silenciou.

Lugar sem foto mostra a imagem da categoria (11, a última é “Outros e não identificados”), na busca, na página, no roteiro e nas listas de incluir parada. Foto de verdade substitui essa imagem. Qual foto da comunidade vira a capa continua `A DEFINIR`.

País visitado é o de uma viagem já passada ou o que a pessoa marcou à mão. País planejado é o de uma viagem futura que ainda não foi visitado. O percentual do mundo usa 195 países. Marca manual pode ser removida. País que veio de uma viagem só sai se a viagem for editada. O mesmo conjunto alimenta o mapa do site.

Neste ciclo de produção entram publicações, avaliação, comentários, curtidas, bloquear e silenciar. Menções, o álbum de mídias e o perfil privado ficam para o ciclo seguinte.

### 6.6 A mesma conta no site

O site (Angular) usa a conta do app. Convidado não entra. Quem entra vê um resumo: quantas viagens, países, cidades e que fração do mundo já marcou, a próxima viagem, as viagens por status e o mapa dos países visitados. Lugar marcado no app aparece nesse mapa. Dali a pessoa gerencia o plano: ver o plano atual, assinar, trocar, aplicar cupom, cancelar a renovação (o ciclo já pago segue até o fim), cartão, Pix ou boleto, e as faturas.

O app, no bloco Plano do Perfil, só mostra o nome do plano vigente. Conta gratuita oferece **Ver PRO**. Conta PRO (paga, cupom ou promocional) oferece **Gerenciar plano**. Os dois abrem o site no navegador do aparelho. O app não mostra preço, não pede cartão e não fala com a loja.

Conta que entrou só com Google pode criar uma senha nesse site. Trocar a senha no app encerra a sessão do site. O site não edita roteiro, não abre o feed, não lança gasto e não conversa com a Maya. `WEB/WEB.md` ainda diz que o site só cuida do plano; a home com mapa já está no código.

## 7. Regras que valem em todo o app

### Sessão

- Sessão ativa pula o login e vai ao Início depois da abertura.
- No celular, depois de um login com Google ou e-mail, a pessoa pode ligar Face ID ou digital. Na abertura seguinte o sistema pede a biometria e, se aceitar, o app renova a sessão e cai no Início. Recusa ou cancelamento volta ao login e mantém a opção ligada. Se o servidor recusar a sessão, a biometria desliga e o login volta. O app não lê a face nem a digital: só recebe sim ou não do sistema. Sem biometria no aparelho, a opção não aparece. O interruptor fica nas configurações do Perfil. No navegador não existe. `00` e `01` ainda não descrevem isso; a spec `046` descreve.
- Login e cadastro abrem os termos (`https://mayahtrip.com/terms`) e a política (`https://mayahtrip.com/policy`) numa folha. Também não estão em `BUSINESS/`.
- Trocar a senha encerra as sessões dos outros aparelhos (e a sessão do site de planos).
- “Sair” encerra só a sessão deste aparelho e volta ao login.
- O @ do perfil é único sem distinguir maiúscula. Vale letra, número, ponto, underline e hífen, de 1 a 80 caracteres. A capa do perfil é uma capa pronta ou uma foto da galeria.

### Notificação

Toda notificação existe na central do app. O push do celular sai pelo Firebase (FCM). Neste ciclo o push mínimo cobre convite, roteiro pronto e gasto de outra pessoa. Sem credencial FCM no ambiente, o push fica pendente e a central continua. Preferência por tipo e push no navegador ficam fora deste ciclo: hoje quem tem o tipo ligado recebe todos. Código de verificação e recuperação de senha seguem por e-mail, no idioma da interface.

### Idioma, moeda e fuso

- Interface só em **Português (Brasil)** `pt-BR`, **English** `en` e **Español** `es`. O mesmo conjunto vale na API, no painel e no site de planos.
- Padrão: “Minha localização”. Escolha do perfil prevalece sobre o lugar. Sem GPS, vale a cidade das preferências; sem ela, o app pede para escolher a cidade. **Não há mais São Paulo como padrão:** a decisão de 02/12/2026 foi superada pela KAN-356 (ver `BUSINESS/35-idioma-e-moeda.md`).
- Espanhol: tratamento **«tú»** (decisão Jean, 02/12/2026 14:41). A revisão por falante nativo ainda não foi feita. Hoje o app mistura formas («Ingrese» ao lado de «tienes»); alinhar é trabalho de código, fora desta doc.
- Moedas de exibição oferecidas: a da localização, euro, real, dólar e libra.
- Fuso mostrado em relação à localização atual (ex.: “+1h”, “Mesmo horário de Lisboa”).

### Maya

Com uma viagem aberta, a Maya recebe título, datas, destinos e paradas, só para ler. O histórico é por viagem e aceita várias sessões; sem viagem, a conversa é global. A cota diária padrão é 20 mensagens no Free e 1000 no PRO (`MAYA_FREE_DAILY_LIMIT` e `MAYA_PRO_DAILY_LIMIT`). Ao estourar, a API responde 429. O modelo padrão é `gpt-4o-mini`, com `gpt-4o` no agente secundário, e o painel pode trocar. Atalho continua só abrindo a tela.

### Viagem pública

Viagem pública aparece na busca. Outras pessoas veem o roteiro, avaliam e podem clonar. Gastos e documentos continuam privados.

### Avisos

Aviso escuro, no máximo dois empilhados, 3,2 s na tela, com Desfazer quando a ação desfaz. Reduzir movimento no aparelho leva as animações a ~0 ms.

### Identidade

Roxo `#2B207F`, lima `#C9FF27`, texto `#15122E`. Plus Jakarta Sans na interface; Instrument Serif nos títulos editoriais. Claro e noturno: `33-aparencia.md` e `BUSINESS.md` §5. A barra inferior tem Início, Explorar, **+**, Carteira e Perfil, e só aparece nas quatro telas raiz. O **+** abre as ações rápidas.

## 8. Requisitos funcionais

Cada item é observável. O detalhe de tela, estado vazio e erro está no arquivo citado.

**Conta**

- RF-1. Dado o app fechado com sessão válida, quando a abertura termina, então o viajante cai no Início sem passar pelo login.
- RF-2. Dado o login, quando a pessoa escolhe Google ou e-mail e senha válidos, então entra na conta. Código de verificação e recuperação de senha chegam por e-mail, no idioma da interface.
- RF-3. Dado o modo convidado, quando a pessoa tenta uma ação da tabela de `04`, então vê a folha de criar conta com o motivo daquela ação e pode continuar explorando.
- RF-3b. Dado Face ID ou digital ligados e uma sessão que o servidor ainda aceita, quando a abertura pede a biometria e a pessoa aceita, então ela chega ao Início sem digitar a senha. Se recusar, cai no login e a opção continua ligada.

**Viagem e roteiro**

- RF-4. Dado o assistente, quando falta destino ou falta data no modo “Datas definidas”, então Continuar permanece desativado.
- RF-5. Dado “Ainda não sei”, quando a viagem é criada, então o status é Rascunho.
- RF-6. Dado período ou duração acima de 14 dias, quando o passo 4 abre, então só “Começar do zero” pode ser escolhido.
- RF-7. Dado roteiro sugerido com ritmo Tranquilo, quando a geração termina, então cada dia tem no máximo 3 paradas.
- RF-8. Dado um lugar no feed, na busca ou na página, quando quem pode editar confirma o dia, então a parada entra no roteiro. Assistente júnior não conclui essa ação.
- RF-9. Dado o cartão na Carteira ou no Início, quando a data de hoje cruza o período, então o selo segue a tabela de status da §6.3.
- RF-9b. Dado quatro ou mais viagens acontecendo ou próximas, quando o Início abre, então aparecem só as três de início mais próximo, e a quarta segue na Carteira. Rascunho e concluída não entram nesse bloco.

**Grupo**

- RF-10. Dado um gasto com pessoas marcadas, quando é salvo, então a divisão é igual entre elas, o valor original fica na moeda do lançamento e a tela mostra a moeda de exibição pelo câmbio do dia.
- RF-11. Dado saldo entre duas ou mais pessoas, quando alguém acerta, então surge o lançamento de acerto, o saldo zera, o total gasto não muda, e Desfazer está disponível.
- RF-12. Dado o papel Assistente júnior, quando abre a viagem, então a aba de gastos não está disponível para ele.
- RF-13. Dado um documento que a pessoa pode ver, quando o aparelho está sem internet, então o documento abre.
- RF-13b. Dado o envio de um documento, quando a pessoa não marca “todos veem”, então só ela vê e apaga aquele arquivo. Quando marca, todos os participantes veem, e apagam o autor, o Dono ou o Viajante supremo. O décimo primeiro arquivo da mesma pessoa na mesma viagem não entra.

**Comunidade e Maya**

- RF-14. Dado o feed, quando a pessoa bloqueia alguém, então posts, comentários e curtidas dessa pessoa somem para quem bloqueou, e a pessoa bloqueada não é avisada.
- RF-15. Dado o feed, quando a pessoa silencia alguém, então só os posts dessa pessoa somem do feed de quem silenciou.
- RF-16. Dado o balão da Maya, quando ela sugere criar viagem, abrir um lugar ou lançar gasto, então o atalho apenas abre a tela. Nenhum dado é gravado pela resposta. Com viagem aberta, a resposta usa título, datas, destinos e paradas só como leitura.
- RF-16b. Dado o Free no limite diário padrão de 20 mensagens (ou o PRO no de 1000), quando a pessoa envia mais uma, então a Maya não responde e a API devolve 429.

**Avisos e preferências**

- RF-17. Dado um convite, um roteiro pronto ou um gasto de outro participante, quando o aviso é emitido no celular, então ele aparece na central e como push. Boas-vindas, comentário, curtida e menção aparecem na central. O código de verificação segue por e-mail.
- RF-18. Dado um idioma ou uma moeda escolhidos no perfil, quando a pessoa muda de país, então a escolha do perfil permanece.
- RF-19. Dado o bloco Plano no Perfil, quando a pessoa toca em Ver PRO ou Gerenciar plano, então o navegador do aparelho abre o site. O app não pede cartão nem preço.
- RF-20. Dado o celular sem internet e uma viagem já aberta, quando a pessoa lança gasto, marca parada como feita ou altera a mala, então a ação fica na fila e sincroniza ao voltar a rede. No navegador, a mesma ação explica que o modo offline não existe ali.
- RF-21. Dado um país marcado à mão, quando a pessoa remove dos visitados, então ele sai do mapa. Dado um país que veio de uma viagem passada, quando ela tenta remover, então o app explica que a saída é editar a viagem.

## 9. Restrições

- Plataformas do app: iOS, Android, web e macOS, em Flutter. Textos fixos via `gen_l10n`, só `pt-BR`, `en` e `es`.
- O app não persiste regra de negócio que a API já aplica: papéis, status, corte dos 14 dias, bloqueio mútuo, moeda original versus moeda de exibição.
- Postgres é a fonte da verdade no servidor. Redis revoga access token. Kafka transporta geração de roteiro, notificação e ingestão. Documento offline fica no aparelho.
- Conteúdo de catálogo em preparação não aparece no app.
- Segredos não entram no app.
- No navegador do app não há biometria nem a base offline. A ação que dependeria dela explica a indisponibilidade.
- Capa de lugar e de viagem em produção vem do armazenamento (GCS). Unsplash só entra quando a capa responde 404. Usuário logado não vê foto fixa de protótipo.
- A geração de roteiro neste ciclo pode ir ao ar sem o worker Kafka dedicado. O progresso usa SSE.

Integrações (todas pela API, nunca pelo app): Google OAuth, SMTP, OpenAI (Maya), Google Places / Directions / clima, Frankfurter (câmbio), ipapi.co (localização padrão), GCS para mídia e documentos, FCM para push, Asaas só no site. Sem Places, a busca por texto cai no OpenStreetMap. O app abre o mapa do sistema com uma URL do Google Maps; não embute o mapa.

## 10. Pronto quando

O app está pronto para este ciclo quando o caminho feliz de cada área da §5 que o grill manteve, para usuário logado, lê e grava na API, e os RF-1 a RF-21 se comprovam no aparelho (ou no navegador, onde a plataforma permitir). Convidado pode usar dados de demonstração, explícitos e limitados ao que `04` permite. Menções, álbum de mídias e perfil privado não entram nesta prova.

Critério visual e de movimento: o protótipo aprovado e `DESIGN.md` / `DESIGN_SYSTEM.md`. Critério de cada tela: o arquivo `BUSINESS/` correspondente e a spec em `.specs/` quando ela existir.

Métrica numérica de sucesso (retenção, viagens criadas, tempo até o primeiro roteiro): **não definida**. Não inventar meta.

## 11. Perguntas em aberto

Nenhuma delas bloqueia este PRD. Bloqueiam só a fatia em que aparecem. Lista canônica: `BUSINESS.md` §10, mais os `A DEFINIR` de cada arquivo.

| Tema | O que falta decidir |
| --- | --- |
| PRO | **Fechado (Jean, 02/12/2026):** vale o seed de HML, **R$ 27,90/mês ou R$ 247,90/ano** (BRL); o painel pode alterar. Free: 1 viagem por IA, 1 viagem ativa, 3 gastos e roteiro manual. PRO: ilimitado, com roteiro por IA, mapas, documentos, mala, compras e multidestino. A cota da Maya já tem padrão (20 / 1000) |
| Cupom | Vale para o app, mas só é aplicado no painel (site de planos); o app não tem campo de cupom |
| Trial e estorno | Não existe trial de 7 dias no código. O que existe é a **janela de estorno de 7 dias** depois do teste gratuito (refund.trial_days, padrão 7) e de 60 dias para cobrança duplicada. Documentado como está hoje (ok do Jean) |
| Notificações do convidado | O convidado só recebe a notificação local de boas-vindas, sem push (ok do Jean) |
| Login | Limite de 10 tentativas com bloqueio progressivo de 1/5/15/60 min: requisito ainda não implementado (KAN-94) |
| Notificação | Preferência por tipo, fora deste ciclo |
| Papéis | Quem além do Dono convida e remove; confirmação ao remover. A ACL de documento já está fechada |
| Feed | Duração real do vídeo e som ligado ou desligado. A ordem de “Para você” já está fechada |
| Mídia | Tamanho e duração máximos (a API hoje limita 10 MB na foto e 50 MB no vídeo). A quantidade (10) já está fechada |
| Moderação | Prazo e retorno ao denunciante. Se a avaliação passa por moderação antes de aparecer |
| Gastos | Divisão desigual; editar e excluir; orçamento; exportar; origem da média de hospedagem |
| Mala | Lista padrão definitiva; mala por pessoa; editar e remover item |
| Documentos | Meus documentos no perfil; tipos e tamanho; links. Quem vê e quem apaga o arquivo da viagem já está fechado |
| Roteiro | Edição da viagem pela capa; limite de dias com data. O mapa abre o app do aparelho |
| Social | Aprovação de seguidor em perfil privado e quem pode marcar, fora deste ciclo |
| Entrada | `00` e `01` ainda não citam biometria, termos nem política. A escolha do lugar ao publicar pelo **+** continua `A DEFINIR` em `13`, embora o app já peça o lugar |
| Maya | Nada do contexto, do histórico nem da cota. Continuam abertos o texto de ajuda além do roteiro e o que a pessoa vê ao bater o limite |

## 12. Fontes

- `BUSINESS/BUSINESS.md` e `00`–`35`
- `ARCHITECTURE.md`
- `WEB/WEB.md` e a home do `mayahtrip-web` (resumo da jornada + plano)
- ADR `0002` (Maya, “Para você”, FCM, mapa no app do sistema) e ADR `0003` (grill de 30 nov 2026)
- Spec `104` (Início com até 3 viagens; o app já aplica o corte)
- Spec `046` (Face ID ou digital; o app já oferece no celular)
- `DESIGN.md`, `DESIGN_SYSTEM.md`
- Protótipo interativo aprovado (16 nov 2026)
