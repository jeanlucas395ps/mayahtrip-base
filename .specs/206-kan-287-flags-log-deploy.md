# 206 — Flags de log de GPT e Google chegam ao .env do deploy (KAN-287)

Status: implementada · Origem: KAN-287 (QA 11038) · Repo: mayahtrip-backend

## Problema
- integration.gpt_call_logs e integration.google_call_logs existiam com as colunas pedidas, mas ficavam com 0 linhas, mesmo com chamadas reais ao Google.
- O deploy-hml.yml define LOG_GPT_ENABLED e LOG_GOOGLE_ENABLED ("true") no env do job, mas scripts/ci/render-dotenv-from-env.py só escreve as chaves da lista KEYS. As duas não estavam lá, então o .env do servidor saía sem as flags e o log ficava desligado.
- Investigação feita só pelo código (nenhum .env foi aberto). O interceptor (fetch global, instalado no onModuleInit do AdminModule) cobre Places, OAuth, FCM e OpenAI, que usam fetch global.

## Padrão da flag
- LOG_GPT_ENABLED e LOG_GOOGLE_ENABLED: só o valor «true» (sem diferenciar maiúsculas e espaços) grava. Ausente, vazio, «false», «1» ou qualquer outro valor não grava.
- A flag é lida a cada chamada (flagLigada); mudar o .env exige só reiniciar o processo.
- Devem estar «true» no .env local (como no .env.example) e no ambiente de deploy (env do job + KEYS do render-dotenv).
- No arranque, o servidor registra «Log de chamadas externas: LOG_GPT_ENABLED=ligado|desligado, LOG_GOOGLE_ENABLED=ligado|desligado», sem valores sensíveis.

## Comportamento
1. render-dotenv-from-env.py escreve LOG_GPT_ENABLED e LOG_GOOGLE_ENABLED quando presentes no ambiente.
2. LogChamadasService.instalar registra o estado das duas flags.

## Fora de escopo
- O .env do mayahtrip-hml (QA local) e o .env do servidor não são alterados por esta spec. Se o .env local do QA não tem LOG_GOOGLE_ENABLED=true, quem cuida do .env (QA/Jean) precisa incluir a linha.

## Testes
log-chamadas-flags.kan287.spec.ts: as duas chaves no KEYS; toda chave LOG_* do deploy-hml.yml está no KEYS; padrão da flag; log de estado no arranque.
?? .specs/206-kan-287-flags-log-deploy.md
