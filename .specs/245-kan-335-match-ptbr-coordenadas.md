# Spec 245 — KAN-335: Matcher do catálogo, normalização pt-BR, custo nulo e coordenadas de áreas

- **Jira:** KAN-335 (épico KAN-306)
- **Branch:** 
- **Target:** 
- **Commits:**
  - :  (0c096fa feat(comunidade): normaliza uploads HEIC/WebP com remocao de EXIF GPS e Cache-Control no GCS (KAN-420) (#124))
  - :  (1912fde fix(roteiro): exibe Preco nao informado quando custo for nulo (KAN-335) (#183))

## Escopo implementado

### AC-O1 — Matcher do catálogo e Google Places sem vínculos errados
- :
  - Rejeita nomes ruidosos com prefixo de código () ou sufixo de barraca/stand (, , ).
  - Impede vínculo de paradas de bairro/parque/mercado/monumento com estabelecimentos comerciais não pedidos (, ).
  - Exige preservação de  quando a parada é um mercado ( ≠ ).
  - Impede vínculo de monumento () com praça ().
  - Prioriza candidatos com menor quantidade de tokens extras e maior popularidade ().

### AC-O2 — Títulos e cidades 100% em pt-BR
- , , , :
  - Adicionadas  e  (ex.: / → ,  → ,  → ,  → ,  → ), mantendo  conforme padrão KAN-274.
  - Aplicadas aos destinos carregados de , cidades planejadas dos dias, transições e blocos de tempo livre.

### AC-O3 — Custos sem «Grátis» por padrão
- Backend:  converte  para  (sem «Grátis» por padrão).
- App (,  e ): adicionada chave  («Preço não informado») exibida quando  ou ; «Grátis» só é exibido quando o valor for explicitamente .

### AC-O4 — Coordenadas de bairros/áreas e monumentos
- : equivalência multilíngue ( ↔ ,  ↔ , etc.) para aceitar traduções pt-BR do Google Places ( → ).
- : persiste / ao resolver no catálogo/Google e usa fallback geográfico da busca na cidade (ou centro da cidade do dia) para bairros/áreas sem  (ex.: ).

## Testes executados
- : 
 RUN  v5.1.2 /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app → **42/42 arquivos, 362/362 testes passando** (incluindo  e ajuste do assert antigo em ).
- : Analyzing .wt-335-app...                                        

   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._sessao') to initialize the field • lib/data/api/cliente_http_autenticado.dart:26:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._aoSessaoInvalida') to initialize the field • lib/data/api/cliente_http_autenticado.dart:29:8 • prefer_initializing_formals
warning • The '!' will have no effect because the receiver can't be null. Try removing the '!' operator • lib/data/api/cliente_http_autenticado.dart:194:30 • unnecessary_non_null_assertion
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/compras_api.dart:89:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/compras_api.dart:90:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/compras_api.dart:91:9 • use_null_aware_elements
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/data/api/comunidade_api.dart:40:7 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/data/api/comunidade_api.dart:517:7 • curly_braces_in_flow_control_structures
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/comunidade_api.dart:586:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/comunidade_api.dart:587:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/comunidade_api.dart:588:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/comunidade_api.dart:745:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/gastos_api.dart:143:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:316:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:317:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:318:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:319:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:320:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:321:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:322:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:429:36 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/perfil_api.dart:429:74 • use_null_aware_elements
   info • The member 'contextoDoDia' overrides an inherited member but isn't annotated with '@override'. Try adding the '@override' annotation • lib/data/api/roteiro_api.dart:250:23 • annotate_overrides
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:354:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:355:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:433:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:434:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:435:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:436:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:437:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:438:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:439:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:440:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:441:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:442:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:443:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:444:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:508:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:509:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:510:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:511:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:512:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:513:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:514:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:515:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:516:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/roteiro_api.dart:643:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/viagens_api.dart:326:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/viagens_api.dart:327:9 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/viagens_api.dart:346:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/data/api/visitas_api.dart:116:9 • use_null_aware_elements
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._caminho') to initialize the field • lib/data/local/banco_local.dart:11:35 • prefer_initializing_formals
   info • The import of '../models/pessoa.dart' is unnecessary because all of the used elements are also provided by the import of 'explorar_repository.dart'. Try removing the import directive • lib/data/repositories/explorar_repository_api.dart:3:8 • unnecessary_import
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._viagens') to initialize the field • lib/data/repositories/notificacoes_repository.dart:20:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._nome') to initialize the field • lib/data/repositories/perfil_repository.dart:137:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._usuario') to initialize the field • lib/data/repositories/perfil_repository.dart:138:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._cidade') to initialize the field • lib/data/repositories/perfil_repository.dart:139:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._bio') to initialize the field • lib/data/repositories/perfil_repository.dart:140:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._link') to initialize the field • lib/data/repositories/perfil_repository.dart:141:8 • prefer_initializing_formals
   info • Use the null-aware operator '?.' rather than an explicit 'null' comparison. Try using '?.' • lib/data/repositories/perfil_repository_api.dart:370:15 • prefer_null_aware_operators
   info • Use the null-aware operator '?.' rather than an explicit 'null' comparison. Try using '?.' • lib/data/repositories/perfil_repository_api.dart:371:12 • prefer_null_aware_operators
   info • Use the null-aware operator '?.' rather than an explicit 'null' comparison. Try using '?.' • lib/data/repositories/perfil_repository_api.dart:372:13 • prefer_null_aware_operators
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/data/repositories/viagens_repository.dart:1125:9 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/data/repositories/viagens_repository.dart:1505:7 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/data/repositories/viagens_repository.dart:2004:7 • curly_braces_in_flow_control_structures
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._prefs') to initialize the field • lib/data/services/dispositivo_id_store.dart:34:9 • prefer_initializing_formals
   info • 'getToken' is deprecated and shouldn't be used. Use register() and onRegistered instead. Try replacing the use of the deprecated member with the replacement • lib/data/services/push_firebase_mobile.dart:35:28 • deprecated_member_use
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._api') to initialize the field • lib/data/services/registro_de_views.dart:6:51 • prefer_initializing_formals
   info • 'GlobalMaterialLocalizations' is deprecated and shouldn't be used. Use GlobalMaterialLocalizations from package:material_ui/material_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • lib/l10n/app_localizations.dart:91:9 • deprecated_member_use
   info • 'GlobalCupertinoLocalizations' is deprecated and shouldn't be used. Use GlobalCupertinoLocalizations from package:cupertino_ui/cupertino_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • lib/l10n/app_localizations.dart:92:9 • deprecated_member_use
warning • Duplicate import. Try removing all but one import of the library • lib/main.dart:24:8 • duplicate_import
warning • Unused import: 'mayahtrip_theme.dart'. Try removing the import directive • lib/ui/core/theme/mayahtrip_colors.dart:2:8 • unused_import
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._esperar') to initialize the field • lib/ui/core/widgets/codigo_verificacao_view_model.dart:58:9 • prefer_initializing_formals
warning • Unused import: '../theme/mayahtrip_theme.dart'. Try removing the import directive • lib/ui/core/widgets/mayah_toast.dart:9:8 • unused_import
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._sessaoRepository') to initialize the field • lib/ui/features/abertura/view_models/abertura_view_model.dart:13:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._biometriaViewModel') to initialize the field • lib/ui/features/abertura/view_models/abertura_view_model.dart:14:8 • prefer_initializing_formals
   info • Don't use 'BuildContext's across async gaps, guarded by an unrelated 'mounted' check. Guard a 'State.context' use with a 'mounted' check on the State, and other BuildContext use with a 'mounted' check on the BuildContext • lib/ui/features/acoes_rapidas/views/acoes_rapidas_sheet.dart:129:9 • use_build_context_synchronously
   info • Don't use 'BuildContext's across async gaps, guarded by an unrelated 'mounted' check. Guard a 'State.context' use with a 'mounted' check on the State, and other BuildContext use with a 'mounted' check on the BuildContext • lib/ui/features/acoes_rapidas/views/acoes_rapidas_sheet.dart:130:37 • use_build_context_synchronously
   info • Don't use 'BuildContext's across async gaps, guarded by an unrelated 'mounted' check. Guard a 'State.context' use with a 'mounted' check on the State, and other BuildContext use with a 'mounted' check on the BuildContext • lib/ui/features/acoes_rapidas/views/acoes_rapidas_sheet.dart:131:36 • use_build_context_synchronously
   info • Don't use 'BuildContext's across async gaps, guarded by an unrelated 'mounted' check. Guard a 'State.context' use with a 'mounted' check on the State, and other BuildContext use with a 'mounted' check on the BuildContext • lib/ui/features/acoes_rapidas/views/acoes_rapidas_sheet.dart:136:7 • use_build_context_synchronously
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._api') to initialize the field • lib/ui/features/acoes_rapidas/views/escolher_lugar_post_sheet.dart:175:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._lat') to initialize the field • lib/ui/features/adicionar_parada/ancora_busca.dart:23:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._lng') to initialize the field • lib/ui/features/adicionar_parada/ancora_busca.dart:24:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._lat') to initialize the field • lib/ui/features/adicionar_parada/ancora_busca.dart:32:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._lng') to initialize the field • lib/ui/features/adicionar_parada/ancora_busca.dart:33:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._api') to initialize the field • lib/ui/features/adicionar_parada/view_models/adicionar_parada_view_model.dart:26:8 • prefer_initializing_formals
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/ui/features/adicionar_parada/views/adicionar_parada_sheet.dart:1466:7 • use_null_aware_elements
   info • The import of '../../../../data/models/avaliacao.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/avaliacoes_repository.dart'. Try removing the import directive • lib/ui/features/avaliar_parada/view_models/avaliar_parada_view_model.dart:8:8 • unnecessary_import
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/avaliar_parada/view_models/avaliar_parada_view_model.dart:199:9 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/avaliar_parada/view_models/avaliar_parada_view_model.dart:302:7 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/avaliar_parada/view_models/avaliar_parada_view_model.dart:406:9 • curly_braces_in_flow_control_structures
   info • The import of '../../../../data/models/avaliacao.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/avaliacoes_repository.dart'. Try removing the import directive • lib/ui/features/avaliar_parada/views/avaliar_parada_sheet.dart:6:8 • unnecessary_import
   info • Unnecessary 'const' keyword. Try removing the keyword • lib/ui/features/avaliar_parada/views/avaliar_parada_sheet.dart:712:26 • unnecessary_const
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/avaliar_parada/views/avaliar_parada_sheet.dart:934:7 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/avaliar_parada/views/avaliar_parada_sheet.dart:989:7 • curly_braces_in_flow_control_structures
   info • Unnecessary use of multiple underscores. Try using '_' • lib/ui/features/avaliar_parada/views/avaliar_parada_sheet.dart:1182:35 • unnecessary_underscores
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._motivo') to initialize the field • lib/ui/features/biometria/biometria.dart:50:9 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._coordenadaFixa') to initialize the field • lib/ui/features/busca/view_models/busca_view_model.dart:57:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._sessaoRepository') to initialize the field • lib/ui/features/confirm_account/view_models/confirm_account_view_model.dart:19:9 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._perfilRepository') to initialize the field • lib/ui/features/confirm_account/view_models/confirm_account_view_model.dart:20:9 • prefer_initializing_formals
warning • Duplicate import. Try removing all but one import of the library • lib/ui/features/convidado/views/criar_conta_sheet.dart:12:8 • duplicate_import
   info • The import of '../../../../data/models/post_feed.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/explorar_repository.dart'. Try removing the import directive • lib/ui/features/explorar/view_models/explorar_view_model.dart:3:8 • unnecessary_import
   info • The import of '../../../../data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/lugares_repository.dart'. Try removing the import directive • lib/ui/features/explorar/views/explorar_view.dart:14:8 • unnecessary_import
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • lib/ui/features/explorar/views/faixa_lugares_salvos.dart:57:26 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • lib/ui/features/explorar/views/faixa_lugares_salvos.dart:162:26 • prefer_interpolation_to_compose_strings
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._api') to initialize the field • lib/ui/features/gastos/view_models/gastos_view_model.dart:22:87 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._viagensRepository') to initialize the field • lib/ui/features/inicio/view_models/inicio_view_model.dart:23:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._notificacoesRepository') to initialize the field • lib/ui/features/inicio/view_models/inicio_view_model.dart:24:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._agora') to initialize the field • lib/ui/features/inicio/view_models/inicio_view_model.dart:25:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._comunidadeApi') to initialize the field • lib/ui/features/inicio/view_models/inicio_view_model.dart:26:8 • prefer_initializing_formals
   info • Use a function declaration rather than a variable assignment to bind a function to a name. Try rewriting the closure assignment as a function declaration • lib/ui/features/inicio/views/inicio_view.dart:229:11 • prefer_function_declarations_over_variables
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._api') to initialize the field • lib/ui/features/lista_de_compras/view_models/lista_de_compras_view_model.dart:7:70 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._api') to initialize the field • lib/ui/features/mala/view_models/mala_view_model.dart:7:57 • prefer_initializing_formals
warning • The '!' will have no effect because the receiver can't be null. Try removing the '!' operator • lib/ui/features/mala/views/mala_view.dart:96:46 • unnecessary_non_null_assertion
   info • Invalid use of a private type in a public API. Try making the private type public, or making the API that uses the private type also be private • lib/ui/features/maya/views/maya_markdown.dart:183:6 • library_private_types_in_public_api
   info • The import of '../../../../data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/lugares_repository.dart'. Try removing the import directive • lib/ui/features/maya/views/maya_sheet.dart:6:8 • unnecessary_import
   info • The import of '../../../../data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/viagens_repository.dart'. Try removing the import directive • lib/ui/features/maya/views/maya_sheet.dart:7:8 • unnecessary_import
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/maya/views/maya_sheet.dart:1061:5 • curly_braces_in_flow_control_structures
   info • Unnecessary use of multiple underscores. Try using '_' • lib/ui/features/meus_documentos/views/meus_documentos_sheet.dart:287:57 • unnecessary_underscores
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._viagensApi') to initialize the field • lib/ui/features/nova_viagem/view_models/nova_viagem_view_model.dart:103:8 • prefer_initializing_formals
   info • The import of '../../../../data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of '../../../../data/repositories/viagens_repository.dart'. Try removing the import directive • lib/ui/features/onde_ja_estive/view_models/onde_ja_estive_view_model.dart:4:8 • unnecessary_import
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._visitasApi') to initialize the field • lib/ui/features/onde_ja_estive/view_models/onde_ja_estive_view_model.dart:17:8 • prefer_initializing_formals
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/onde_ja_estive/view_models/onde_ja_estive_view_model.dart:165:9 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/onde_ja_estive/view_models/onde_ja_estive_view_model.dart:278:7 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/onde_ja_estive/views/onde_ja_estive_view.dart:184:17 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/onde_ja_estive/views/onde_ja_estive_view.dart:186:17 • curly_braces_in_flow_control_structures
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • lib/ui/features/pagina_do_lugar/views/galeria_do_lugar_view.dart:15:63 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • lib/ui/features/pagina_do_lugar/views/galeria_do_lugar_view.dart:53:28 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • lib/ui/features/pagina_do_lugar/views/galeria_do_lugar_view.dart:155:21 • prefer_interpolation_to_compose_strings
   info • Unnecessary use of multiple underscores. Try using '_' • lib/ui/features/perfil/views/escolher_capa_sheet.dart:135:53 • unnecessary_underscores
   info • Unnecessary use of multiple underscores. Try using '_' • lib/ui/features/perfil/views/escolher_capa_sheet.dart:135:57 • unnecessary_underscores
warning • Unused import: 'package:flutter_svg/flutter_svg.dart'. Try removing the import directive • lib/ui/features/perfil/views/perfil_view.dart:2:8 • unused_import
   info • Unnecessary use of multiple underscores. Try using '_' • lib/ui/features/perfil/views/perfil_view.dart:964:29 • unnecessary_underscores
   info • Unnecessary use of multiple underscores. Try using '_' • lib/ui/features/perfil/views/perfil_view.dart:964:33 • unnecessary_underscores
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._userId') to initialize the field • lib/ui/features/perfil_publico/view_models/perfil_publico_view_model.dart:20:96 • prefer_initializing_formals
warning • The declaration '_escolherHora' isn't referenced. Try removing the declaration of '_escolherHora' • lib/ui/features/roteiro_lista/views/hospedagem_sheet.dart:249:16 • unused_element
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/ui/features/roteiro_lista/views/momento_hospedagem_sheet.dart:296:7 • use_null_aware_elements
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/ui/features/roteiro_lista/views/roteiro_lista_view.dart:188:9 • use_null_aware_elements
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/roteiro_lista/views/roteiro_lista_view.dart:260:7 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/roteiro_lista/views/roteiro_lista_view.dart:486:9 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/roteiro_lista/views/roteiro_lista_view.dart:516:9 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • lib/ui/features/roteiro_lista/views/roteiro_lista_view.dart:1557:7 • curly_braces_in_flow_control_structures
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • lib/ui/features/roteiro_mapa/mapa_tiles.dart:97:45 • use_null_aware_elements
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._sessaoRepository') to initialize the field • lib/ui/features/sign_in/view_models/sign_in_view_model.dart:91:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._perfilRepository') to initialize the field • lib/ui/features/sign_in/view_models/sign_in_view_model.dart:92:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._guardarUsuarioApple') to initialize the field • lib/ui/features/sign_in/view_models/sign_in_view_model.dart:96:8 • prefer_initializing_formals
   info • Use an initializing formal to assign a parameter to a field. Try using an initializing formal ('this._vincularConvite') to initialize the field • lib/ui/features/sign_in/view_models/sign_in_view_model.dart:97:8 • prefer_initializing_formals
   info • Don't use 'BuildContext's across async gaps. Try rewriting the code to not use the 'BuildContext', or guard the use with a 'mounted' check • lib/ui/features/sign_in/views/sign_in_view.dart:344:29 • use_build_context_synchronously
   info • Don't use 'BuildContext's across async gaps. Try rewriting the code to not use the 'BuildContext', or guard the use with a 'mounted' check • lib/ui/features/sign_in/views/sign_in_view.dart:471:29 • use_build_context_synchronously
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/data/kan_235_aliases_test.dart:3:8 • unused_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/data/kan_235_aliases_test.dart:4:8 • unused_import
   info • Use the null-aware marker '?' rather than a null check via an 'if'. Try using '?' • test/data/repositories/viagens_repository_api_test.dart:37:3 • use_null_aware_elements
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:23:12 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:40:12 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:47:12 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:57:12 • prefer_interpolation_to_compose_strings
warning • The value of the local variable 'cores' isn't used. Try removing the variable or using it • test/ui/core/theme/kan_364_botoes_tonais_test.dart:68:29 • unused_local_variable
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:88:19 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:97:119 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:101:19 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:139:25 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_botoes_tonais_test.dart:161:25 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_contraste_test.dart:19:11 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/core/theme/kan_364_contraste_test.dart:68:12 • prefer_interpolation_to_compose_strings
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/adicionar_parada/kan_231_personalizada_test.dart:4:8 • unused_import
   info • The import of 'package:mayahtrip_app/data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/adicionar_parada/kan_248_topo_test.dart:3:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/adicionar_parada/kan_248_topo_test.dart:4:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/adicionar_parada/kan_273_resultados_test.dart:3:8 • unnecessary_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/detalhe_da_parada/kan_232_planejamento_test.dart:5:8 • unused_import
   info • 'package:flutter/material.dart' is deprecated and shouldn't be used. Use package:material_ui/material_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • test/ui/features/explorar/kan_173_explorar_perfil_mapa_i18n_test.dart:1:1 • deprecated_member_use
   info • 'GlobalMaterialLocalizations' is deprecated and shouldn't be used. Use GlobalMaterialLocalizations from package:material_ui/material_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • test/ui/features/explorar/kan_173_explorar_perfil_mapa_i18n_test.dart:14:9 • deprecated_member_use
   info • 'GlobalCupertinoLocalizations' is deprecated and shouldn't be used. Use GlobalCupertinoLocalizations from package:cupertino_ui/cupertino_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • test/ui/features/explorar/kan_173_explorar_perfil_mapa_i18n_test.dart:16:9 • deprecated_member_use
   info • The import of 'package:mayahtrip_app/data/models/post_feed.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/explorar_repository.dart'. Try removing the import directive • test/ui/features/explorar/kan_186_contagens_test.dart:3:8 • unnecessary_import
   info • 'package:flutter/material.dart' is deprecated and shouldn't be used. Use package:material_ui/material_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • test/ui/features/inicio/kan_173_residuos_i18n_test.dart:1:1 • deprecated_member_use
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • test/ui/features/maya/maya_view_model_api_test.dart:23:11 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • test/ui/features/maya/maya_view_model_api_test.dart:39:11 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • test/ui/features/maya/maya_view_model_api_test.dart:191:9 • curly_braces_in_flow_control_structures
   info • Statements in an if should be enclosed in a block. Try wrapping the statement in a block • test/ui/features/maya/maya_view_model_api_test.dart:193:9 • curly_braces_in_flow_control_structures
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/notificacoes/kan_362_notificacoes_gasto_perfil_test.dart:4:8 • unnecessary_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/nova_viagem/kan_120_circle_flags_test.dart:9:8 • unused_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/nova_viagem/kan_120_circle_flags_test.dart:11:8 • unused_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/nova_viagem/kan_122_contador_adultos_criancas_test.dart:9:8 • unused_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/nova_viagem/kan_122_contador_adultos_criancas_test.dart:11:8 • unused_import
   info • The local variable '_geoVazioParaZzzzqq' starts with an underscore. Try renaming the variable to not start with an underscore • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:321:18 • no_leading_underscores_for_local_identifiers
   info • The local variable '_geoErro' starts with an underscore. Try renaming the variable to not start with an underscore • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:336:18 • no_leading_underscores_for_local_identifiers
   info • Unnecessary escape in string literal. Remove the '\' escape • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:345:25 • unnecessary_string_escapes
   info • Unnecessary escape in string literal. Remove the '\' escape • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:345:58 • unnecessary_string_escapes
   info • The local variable '_tocarUltimoChipSemCriar' starts with an underscore. Try renaming the variable to not start with an underscore • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:379:18 • no_leading_underscores_for_local_identifiers
warning • The '!' will have no effect because the receiver can't be null. Try removing the '!' operator • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:488:44 • unnecessary_non_null_assertion
warning • The '!' will have no effect because the receiver can't be null. Try removing the '!' operator • test/ui/features/nova_viagem/nova_viagem_wizard_test.dart:506:44 • unnecessary_non_null_assertion
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/onde_ja_estive/onde_ja_estive_view_model_test.dart:2:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/onde_ja_estive/onde_ja_estive_view_test.dart:5:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/pagina_do_lugar/kan_276_detalhe_test.dart:4:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/pagina_do_lugar/kan_358_detalhe_test.dart:8:8 • unnecessary_import
warning • A value for optional parameter 'falhaSalvar' isn't ever given. Try removing the unused parameter • test/ui/features/pagina_do_lugar/kan_358_detalhe_test.dart:42:51 • unused_element_parameter
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/features/pagina_do_lugar/kan_358_detalhe_test.dart:123:21 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/features/pagina_do_lugar/kan_358_detalhe_test.dart:123:40 • prefer_interpolation_to_compose_strings
   info • Use interpolation to compose strings and values. Try using string interpolation to build the composite string • test/ui/features/pagina_do_lugar/kan_358_reabrir_test.dart:34:17 • prefer_interpolation_to_compose_strings
   info • The import of 'package:mayahtrip_app/data/models/lugar.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/pagina_do_lugar/kan_359_icones_info_test.dart:3:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/perfil/kan_325_contadores_perfil_test.dart:4:8 • unnecessary_import
warning • Unused import: 'package:mayahtrip_app/data/api/api_config.dart'. Try removing the import directive • test/ui/features/perfil/perfil_view_test.dart:2:8 • unused_import
warning • The declaration '_LauncherFake' isn't referenced. Try removing the declaration of '_LauncherFake' • test/ui/features/perfil/perfil_view_test.dart:19:7 • unused_element
   info • The import of 'package:mayahtrip_app/data/models/post_feed.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/explorar_repository.dart'. Try removing the import directive • test/ui/features/perfil_publico/perfil_publico_view_test.dart:6:8 • unnecessary_import
   info • The import of 'package:mayahtrip_app/data/models/pessoa.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/explorar_repository.dart'. Try removing the import directive • test/ui/features/privacidade_bloqueios/privacidade_bloqueios_view_model_test.dart:2:8 • unnecessary_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/roteiro_lista/kan_233_alternativa_test.dart:5:8 • unused_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/roteiro_lista/kan_255_hospedagem_test.dart:3:8 • unused_import
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/roteiro_lista/kan_257_momento_hospedagem_test.dart:3:8 • unnecessary_import
warning • Unused import: 'package:mayahtrip_app/data/repositories/lugares_repository.dart'. Try removing the import directive • test/ui/features/roteiro_lista/kan_265_dia_cheio_test.dart:4:8 • unused_import
   info • The import of 'package:mayahtrip_app/data/models/viagem.dart' is unnecessary because all of the used elements are also provided by the import of 'package:mayahtrip_app/data/repositories/viagens_repository.dart'. Try removing the import directive • test/ui/features/roteiro_lista/kan_281_remover_test.dart:3:8 • unnecessary_import
   info • Unnecessary use of string interpolation. Try replacing the string literal with the variable name • test/ui/features/sign_in/kan_167_km_legendas_test.dart:25:12 • unnecessary_string_interpolations
warning • Unused import: 'package:mayahtrip_app/data/api/auth_api.dart'. Try removing the import directive • test/ui/features/sign_in/sign_in_view_model_apple_test.dart:3:8 • unused_import
   info • 'package:flutter/material.dart' is deprecated and shouldn't be used. Use package:material_ui/material_ui.dart instead. This feature was deprecated after v3.47.0-0.0.pre. Try replacing the use of the deprecated member with the replacement • test/ui/features/sign_in/sign_in_view_model_google_test.dart:1:1 • deprecated_member_use (0 issues nos arquivos alterados) e 00:00 +0: loading /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_295_seu_plano_test.dart
00:00 +0: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_view_model_test.dart: DetalheDaParadaViewModel (020-detalhe-da-parada.md) AC-2: alternarFeito() marca e devolve o aviso "{lugar} feito"
00:00 +1: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_view_model_test.dart: DetalheDaParadaViewModel (020-detalhe-da-parada.md) AC-2: desmarcar (Desfazer) não devolve aviso
00:00 +2: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_view_model_test.dart: DetalheDaParadaViewModel (020-detalhe-da-parada.md) AC-4: remover() tira a parada do dia
00:00 +3: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_view_model_test.dart: DetalheDaParadaViewModel (020-detalhe-da-parada.md) AC-5: Assistente júnior não pode editar
00:00 +4: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_view_model_test.dart: DetalheDaParadaViewModel (020-detalhe-da-parada.md) papéis normais podem editar
00:00 +5: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_295_seu_plano_test.dart: KAN-295: o plano preenchido mostra horário, dia, ingresso, link e notas
00:00 +6: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_296_editar_test.dart: KAN-296: a folha mostra dia, horário, duração, ingresso e o rodapé
00:00 +7: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_296_editar_test.dart: KAN-296: a folha mostra dia, horário, duração, ingresso e o rodapé
00:00 +8: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +9: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +10: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +11: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +12: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +13: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +14: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +15: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_277_fechar_test.dart: KAN-277: o botão fecha e o Esc devolve o foco
00:01 +16: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_298_informacoes_test.dart: KAN-298: informações, site e telefone
00:01 +17: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_298_informacoes_test.dart: KAN-298: informações, site e telefone
00:01 +18: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_298_informacoes_test.dart: KAN-298: informações, site e telefone
00:01 +19: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_298_informacoes_test.dart: KAN-298: informações, site e telefone
00:02 +20: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_298_informacoes_test.dart: KAN-298: informações, site e telefone
00:02 +21: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_297_dicas_test.dart: KAN-297: o resumo e o cartão mostram nota, barras e útil
00:02 +22: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_297_dicas_test.dart: KAN-297: o resumo e o cartão mostram nota, barras e útil
00:02 +23: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_297_dicas_test.dart: KAN-297: o resumo e o cartão mostram nota, barras e útil
00:02 +24: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_sheet_test.dart: DetalheDaParadaSheet (020-detalhe-da-parada.md) AC-1: mostra dia/horário, nome, nota, tags e os 3 botões
00:02 +25: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_sheet_test.dart: DetalheDaParadaSheet (020-detalhe-da-parada.md) AC-1: mostra dia/horário, nome, nota, tags e os 3 botões
00:02 +26: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_sheet_test.dart: DetalheDaParadaSheet (020-detalhe-da-parada.md) AC-1: mostra dia/horário, nome, nota, tags e os 3 botões
00:02 +27: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_sheet_test.dart: DetalheDaParadaSheet (020-detalhe-da-parada.md) AC-1: mostra dia/horário, nome, nota, tags e os 3 botões
00:02 +28: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_sheet_test.dart: DetalheDaParadaSheet (020-detalhe-da-parada.md) AC-1: mostra dia/horário, nome, nota, tags e os 3 botões
00:02 +29: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:02 +30: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:02 +31: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:02 +32: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:03 +33: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:03 +34: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:03 +35: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:03 +36: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: topo mostra posição, galeria, nome e chips
00:03 +37: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/detalhe_da_parada_sheet_test.dart: DetalheDaParadaSheet (020-detalhe-da-parada.md) AC-4: Remover tira a parada do dia
00:03 +38: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: uma foto esconde o contador e sem foto mostra o tile
00:03 +39: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: uma foto esconde o contador e sem foto mostra o tile
00:03 +40: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_293_topo_test.dart: KAN-293: uma foto esconde o contador e sem foto mostra o tile
00:04 +41: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +42: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +43: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +44: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +45: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +46: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +47: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:04 +48: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_278_editar_test.dart: KAN-278: editar o horário para 13:00 reordena o dia
00:05 +49: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_294_acoes_test.dart: KAN-294: a linha traz Feito, Rota em destaque, Gasto e Alternativa
00:05 +50: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_232_planejamento_test.dart: KAN-232: o detalhe grava preço, link, status e notas
00:05 +51: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_232_planejamento_test.dart: KAN-232: o detalhe grava preço, link, status e notas
00:05 +52: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_232_planejamento_test.dart: KAN-232: o detalhe grava preço, link, status e notas
00:05 +53: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_232_planejamento_test.dart: KAN-232: o detalhe grava preço, link, status e notas
00:06 +54: /Users/jeanlucas/Projects/myiatrip/mayahtrip/.wt-335-app/test/ui/features/detalhe_da_parada/kan_232_planejamento_test.dart: KAN-232: status e preço aparecem na lista do dia
00:06 +55: All tests passed! → **55/55 testes passando**.
