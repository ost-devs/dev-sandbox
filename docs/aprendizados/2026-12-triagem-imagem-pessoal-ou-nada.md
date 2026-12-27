# Triagem de ferramentas: o que entra na imagem, o que é pessoal e o que não entra

- **Data:** 2026-12
- **Ambiente:** dev-sandbox v0.5 (trixie), Claude Code, projetos ferrum, tss e visao-hotel
- **Base:** evidência (seis linhas do `~/.dev-sandbox/feedback.md`, triadas em 2026-12-27; `strace` e Xvfb
  testados no container, sem root)

## Sintoma
Os agentes anotaram seis faltas em três projetos. Nem toda falta pede um pacote na imagem.

## Causa e solução

| Pedido | Destino | Motivo |
|---|---|---|
| `poppler-utils` (7 MB) | Imagem | Ler PDF é comum em qualquer projeto; o Read do Claude usa o `pdftoppm` |
| `xvfb` (16 MB) | Imagem | A imagem compila Tauri, mas não abria a janela |
| `strace` (3 MB) | Imagem | Pequeno e sem contorno equivalente |
| Fonte de emoji (11 MB) | Imagem | Screenshot de página com emoji mostrava quadradinhos |
| Fontes devanágari e CJK (134 MB) | `local/extra.sh` | Pesadas, e só um projeto precisou |
| npm 11 | Node 24 na imagem | O npm 10 vem com o Node 22, que perde o suporte em 04/2027. Trocar só o npm esconderia a causa |
| `gh` (36 MB) | Não entra | Sem login, que falta [de propósito](./2026-12-falta-proposital-vira-pedido.md), quase nada funciona; dado público sai por `curl` na API |

Perguntas que decidiram, nesta ordem:

1. A falta é proposital?
2. É sintoma de algo desatualizado? Então atualize a causa.
3. Serve a qualquer projeto, ou custa quase nada? Imagem.
4. É pesada e só um projeto usa? `local/extra.sh`.

O `strace` e o Xvfb funcionam com `--cap-drop ALL` e `no-new-privileges`. O Xvfb avisa que o dono de
`/tmp/.X11-unix` deveria ser o root; um programa GTK conectou mesmo assim.

## O que mudou no dev-sandbox
`Dockerfile`, `nuvem/setup.sh` e `sandbox/AGENTS.md` (precisa de rebuild).

Conferido na imagem reconstruída em 2026-12-27: Node 24.24.0 com npm 11.21.3, `pdftotext`, `strace`, fontes, e a
janela de um app Tauri v2 mínimo aberta com `xvfb-run` e capturada em imagem.

A captura precisou de um script, porque a imagem não tinha com o que salvar a tela virtual. Por isso entrou também o
`imagemagick` (10 MB; `import -window root tela.png`). Lição: teste a ferramenta nova até o resultado que o
agente precisa ver, não só até ela abrir.
