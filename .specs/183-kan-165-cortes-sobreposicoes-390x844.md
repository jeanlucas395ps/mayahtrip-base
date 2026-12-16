# 183 — KAN-165: cortes e sobreposições em 390x844

**Repo:** mayahtrip-app (perfil, maya, roteiro_lista, mala, viagem_capa, explorar)
**Branch:** feat/kan-165-cortes-390x844

## Problema (QA em 390x844)
- **AC-O1** — na Jornada do Perfil o rótulo «Continentes» aparecia como «Continent…» (ellipsis).
- **AC-O2** — o balão da Maya cobria o fim das listas: «Publicações em breve»/fim do Perfil, «+ Adicionar parada» do Roteiro e o campo «Adicionar item à mala» (botão +).
- **AC-O3** — abas cortadas: nas abas da viagem (Roteiro/Gastos/Mala/Compras/Docs) «Docs» ficava pela metade; no Explorar «Próximas viagens/Salvos» ficavam fora da tela sem sinal claro de rolagem.

## Decisão
- **Continentes:** o rótulo do indicador usa `FittedBox(scaleDown)` numa linha: encolhe até caber, sem reticências. Vale para todos os indicadores da Jornada.
- **Balão:** `MayaBalao.reservaInferior(context, estilo)` devolve a distância da base + altura do balão + 16 de respiro. Perfil (balão completo sobre a barra), Roteiro e Mala (só avatar) usam esse valor como padding inferior da lista, então o fim da lista rola para fora da área do balão. O balão não muda de posição nem de tamanho.
- **Abas da viagem:** as abas dividem a largura (`Expanded`) e o rótulo encolhe se faltar espaço; todas ficam inteiras e visíveis, sem scroll horizontal.
- **Abas do Explorar:** mantém o scroll horizontal e o degradê do protótipo, e ganha uma seta (›) à direita enquanto houver abas além da borda; ao tocar, rola até o fim; some no fim.
- Sem texto novo, sem l10n, sem backend.

## Fora do escopo
360x640 (AC-D1, desejável) e tema escuro não foram alterados; as mudanças não os pioram (rótulos encolhem, listas só ganham respiro).

## Testes
`test/ui/features/kan_165_cortes_390x844_test.dart` (390x844): «Continentes» sem reticências; fim do Perfil, da Mala e do Roteiro sem sobrepor o balão; 5 abas da viagem dentro da tela; seta das abas do Explorar aparece e some.

## AC
- O1: Perfil → Jornada: «Continentes» inteiro.
- O2: rolar até o fim em Perfil, Roteiro e Mala: nada fica sob o balão da Maya.
- O3: viagem: as 5 abas visíveis; Explorar: seta indica mais abas.
