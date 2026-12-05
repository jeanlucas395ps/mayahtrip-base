# 178 — KAN-166: cidade e país reais no chip de localização do Perfil

**Repos:** mayahtrip-backend (identidade), mayahtrip-app (perfil, l10n)
**Branch:** feat/kan-166-chip-localizacao-perfil
**Decisão do Jean (05/12):** opção 2. Escopo alargado ao backend para cumprir o AC-O1 («Lisboa, Portugal» no idioma da interface).

## Problema
O chip sobre a capa do Perfil mostrava sempre «Sua localização»: o app só lia `profile.cidade` (null). As preferências tinham cidade/país do ipapi, em inglês («Lisbon»).

## Contrato
- `GET /v1/me/preferences?idioma=pt-BR|en|es` (e `PATCH`): `cidade` e `pais` vêm traduzidos por `geography.geographic_translations`.
  - País: procurado pelo ISO2 do ipapi.
  - Cidade: procurada pelo nome original ou por qualquer tradução, dentro do país; entre várias, a popular primeiro.
  - Sem correspondência ou sem tradução: nome original.
- Sem `?idioma` (ou com idioma inválido): comportamento anterior, sem tradução.
- Implementação: porta `TRADUTOR_LUGAR` (`GeografiaTradutorDeLugar`). Falha no BD devolve o original e regista um warning.

## App
- `PreferenciasApi.cidade/pais`; `lerPreferencias(idioma:)`.
- `PerfilRepository.rotuloLocalizacao`: cidade do perfil; senão «cidade, país» das preferências; senão null.
- `carregarLocalizacao(idioma)`: o Perfil relê as preferências no idioma da UI (1 GET por idioma).
- Chip sem cidade: «Definir localização» (pt/pt_BR), «Set location» (en), «Definir ubicación» (es). Tocar abre Editar perfil.

## AC-O1
Usuário com cidade nas preferências → o chip mostra «Lisboa, Portugal» no idioma da interface.
