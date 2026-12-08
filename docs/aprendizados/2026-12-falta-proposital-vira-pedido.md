# Uma falta proposital vira pedido de ferramenta

- **Data:** 2026-12
- **Ambiente:** dev-sandbox v0.5 (trixie), Claude Code, projetos borrow-checked e ferrum
- **Base:** evidência (três linhas do `~/.dev-sandbox/feedback.md` entre 2026-11-02 e 2026-12-05,
  triadas em 2026-12-08)

## Sintoma
Os agentes anotaram três ferramentas faltando:

| Pedido | Projeto | Contorno do agente |
|---|---|---|
| `RUSTUP_HOME` persistente (nightly, miri, rust-src) | borrow-checked | reinstalar a cada container |
| credencial para `git push` / `gh` | ferrum | commits ficam locais |
| GNU time (`/usr/bin/time`) | ferrum | wrapper em Python com `getrusage` |

## Causa
Cada pedido tinha uma causa diferente:

- **miri:** o pedido certo, mas com a solução errada. Persistir o `/usr/local/rustup` esconderia as
  toolchains da imagem e as deixaria paradas nos rebuilds. O que faltava era o miri no nightly opcional
  (`WITH_RUST_NIGHTLY`, criado depois do pedido).
- **push:** não falta nada. O container fica sem chaves de propósito: o remoto é o único backup que o agente
  não consegue apagar ([backup e git](../guias/backup-e-git.md)). Só que a regra estava nos guias para humanos,
  e não no `sandbox/AGENTS.md`. O agente tentou, falhou e registrou como ferramenta faltando.
- **time:** faltava mesmo. É o caso clássico do [agente que contorna em
  silêncio](./2026-10-agente-contorna-ferramenta-faltando.md), só que desta vez ele avisou.

## Solução
- `WITH_RUST_NIGHTLY=1` instala o nightly com `miri` e `rust-src` (`--allow-downgrade`, para o caso de o
  nightly do dia vir sem o miri). O nightly fica uns 94 MB maior. O sysroot do miri (~90 MB) vai para
  `~/.cache/miri`, que persiste.
- Uma linha no `sandbox/AGENTS.md`: sem credenciais de git de propósito; o push é do usuário, pelo host.
- O pacote `time` no `Dockerfile` e no `nuvem/setup.sh`.

Lição da triagem: antes de pôr uma ferramenta na imagem, pergunte se a falta é proposital. Se for,
quem precisa mudar é a instrução, não o `Dockerfile`.

Para testar o rustup dentro do container, use um `RUSTUP_HOME` novo: alterar a toolchain que veio na
imagem falha com `Invalid cross-device link` (overlayfs), coisa que o build não sofre.

## O que mudou no dev-sandbox
`Dockerfile`, `nuvem/setup.sh` e `sandbox/AGENTS.md` (precisa de rebuild).
