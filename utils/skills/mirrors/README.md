# Mirrors: cópias de fontes de fora

Copia repositórios git, sites de documentação e artigos da web para
`mirrors/<nome>/` no seu projeto, somente leitura e fora do git, para o
Claude ler dali em vez de buscar na web. O `mirrors/mirrors.json` (vai pro
git) guarda de onde vem cada cópia.

Guias completos: [repositórios](../../../docs/claude-code/mirrors.md),
[sites de documentação](../../../docs/claude-code/mirrors-de-sites.md) e
[artigos da web](../../../docs/claude-code/mirrors-de-artigos.md).
Instalar: `utils/skills/install-skill.sh mirrors` ([como](../README.md#instalar)).

### Repositórios git

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Copiar um repositório | "espelhe https://github.com/rust-lang/book como rust-book" | `... --add rust-book <url>` |
| Sempre na versão mais nova | "... sempre atualizado" | o mesmo com `--follow` |
| Só uma pasta | "espelhe só a pasta `src` de ..." | o mesmo com `--include src` |
| Fixar na versão mais nova | `/mirrors pin rust-book` | `... --pin rust-book` |
| Fixar numa versão publicada | "fixe lezer/common na versão 1.5.2" | `... --pin lezer/common @1.5.2` |

### Sites de documentação (`llms.txt`)

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Copiar a documentação | "espelhe https://code.claude.com/docs/llms.txt como claude-code-docs, só em inglês" | `... --add claude-code-docs <url> --include en` |
| Atualizar agora (o normal é no máximo uma vez por dia) | "atualize claude-code-docs agora" | `... --refresh claude-code-docs` |

### Artigos da web

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Guardar um artigo em Markdown | "capture este artigo como testes: <url>" | `... --add testes <url> --web` |
| Ver o que os artigos citam | "o que os artigos de testes citam?" | `... --links testes` |
| Ver se mudaram | "atualize os artigos de testes" | `... --refresh testes` |

### Para todos

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Baixar tudo (depois de clonar o projeto) | `/mirrors` | `...` |
| Ver o que falta ou está velho | `/mirrors check` | `... --check` |
| Desligar a atualização automática (ela se liga no primeiro uso) | "desligue a atualização automática da mirrors" | `... --no-hook` (religar: `--hook`) |
| Saber quais textos citam páginas que mudaram | "quais docs citam páginas que mudaram em claude-code-docs?" | `... --stale claude-code-docs docs/` |
| Cópia que você pode editar (grifar, anotar no Obsidian) | "capture este artigo como testes, editável: <url>" | `... --add testes <url> --web --writable` |
| Tirar um espelho | `/mirrors remove rust-book` | `... --remove rust-book` |

Depois de adicionar, fixar ou remover, faça commit do `mirrors/mirrors.json`.
