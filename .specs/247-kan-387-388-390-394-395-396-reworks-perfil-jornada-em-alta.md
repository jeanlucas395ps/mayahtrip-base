# Spec 247 — Reworks QA (1ª reprovação) do Épico KAN-381 (KAN-387, KAN-388, KAN-394, KAN-395, KAN-396, KAN-390)

## Contexto
Corrige as 6 reprovações de 1ª rodada reportadas pelo QA no épico **KAN-381 (Perfil público e Jornada)**, entregues na branch \`stage\`.

## Alterações por bloco

### 1. Aba Jornada no Perfil Público — KAN-387, KAN-388, KAN-394
- **Backend** (\`mayahtrip-backend\` PR #125, commit \`2ad599d\`):
  - \`PerfilTypeOrmRepositorio.jornadaPublica\` (\`GET /profiles/:username/journey\`) agora agrega e retorna \`nomesCidades: string[]\` (nomes traduzidos no locale da requisição e ordenados alfabeticamente) por país em \`resumoPaises\`.
  - Cobertura de teste: \`perfil-typeorm.repositorio.spec.ts\` (59 arquivos / 397 testes passando em \`src/modules/identidade/\`).
- **App** (\`mayahtrip-app\` PR #184, commit \`8439e13\`):
  - \`ResumoPaisApi\` lê \`nomesCidades\`.
  - Helper \`_codigosVisitadosNoMapa\` converte códigos ISO-2 (\`PT\`, \`BR\`, \`US\`, etc.) retornados pela API para \`PaisMundo.codigo\` (ISO-3: \`PRT\`, \`BRA\`, \`USA\`) esperado por \`MapaMundoWidget\`, pintando os países visitados em \`#2B207F\` tanto no mini-mapa do cartão quanto no mapa da aba Jornada (KAN-387 AC-O1, KAN-394 AC-O4).
  - \`_AbaJornada\` convertida para \`StatefulWidget\` com linhas expansíveis (\`InkWell\`) exibindo \`nomesCidades\` (13/500, sem datas) ao tocar em cada país (KAN-387 AC-O2, KAN-394 AC-O6).
  - Aba \`Jornada\` desabilitada visual e funcionalmente quando \`jornadaVisivel=false\` (\`estado == 'oculta' || 'privada'\`), mantendo os posts visíveis e bloqueando troca de aba (KAN-388 AC-O1).
  - Cobertura de teste: \`test/ui/features/perfil_publico/kan_387_388_394_jornada_test.dart\` (18/18 testes passando em \`perfil_publico/\`).

### 2. Post aberto a partir do Perfil Público — KAN-395, KAN-396
- **App** (\`mayahtrip-app\` PR #186, commit \`c7da484\`):
  - \`PostsDoPerfilView\` passou a usar \`Scaffold(appBar: AppBar(...))\` + \`CustomScrollView(center: _centerKey)\` com \`SliverList\` anterior (reverso) e \`SliverList\` central a partir de \`indiceInicial\`, garantindo abertura imediata no post tocado no topo da viewport (KAN-395 AC-O2).
  - \`ExplorarView\` e \`PerfilView\` agora repassam \`viagensRepository\`, \`lugaresRepository\`, \`comentariosRepository\` e \`exigirConta\` ao abrir \`PerfilPublicoView\`, com fallback \`LugaresRepositoryApi()\` em \`PostsDoPerfilView._abrirInserir\`, habilitando \`+ Roteiro\` (KAN-395 AC-O7, KAN-396 AC-O7).
  - Menu \`···\` → \`Denunciar post\` em \`PostsDoPerfilView\` abre folha de motivos (\`MotivoDenuncia\`) e envia à API via \`ExplorarRepositoryApi.denunciarPost\` (\`POST /v1/reports\`) (KAN-396 AC-O8).
  - Cobertura de teste: \`test/ui/features/perfil_publico/kan_395_396_posts_do_perfil_test.dart\` (21/21 testes passando em \`perfil_publico/\`).

### 3. Card «Em alta na semana» no Início — KAN-390
- **App** (\`mayahtrip-app\` PR #188, commit \`c4cc491\`):
  - Adicionado \`ExplorarRepository.buscarPostPorId\` (com fallback em \`ExplorarRepositoryApi\` consultando \`em-alta\` e \`para-voce\`).
  - \`InicioView._abrirPostEmAlta(postId)\` ativa a aba Explorar e abre o post clicado em \`PostsDoPerfilView\`; voltar fecha o post e permanece na aba Explorar (KAN-390 AC-O1/AC-O2). Caso o post não esteja mais disponível, exibe toast «Este post não está mais disponível» e permanece no Explorar.
  - Cobertura de teste: \`test/ui/features/inicio/kan_390_em_alta_abrir_post_test.dart\` (50/50 testes passando em \`inicio/\`).
