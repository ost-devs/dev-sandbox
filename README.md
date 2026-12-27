# dev-sandbox

Duas coisas num repositório só (o sandbox também roda na nuvem do Claude):

| Parte | O que é | Precisa de Docker? |
|---|---|---|
| **O sandbox** | Ambiente Docker para rodar agentes de IA de programação (Claude Code, Codex, Antigravity CLI) **isolados do seu sistema** | Sim |
| **[O sandbox na nuvem](docs/guias/nuvem.md)** | O mesmo ambiente numa VM da Anthropic, pelo claude.ai/code: abre no navegador, no app do celular ou do PC, sem Docker (só Claude Code) | Não |
| **[O kit para qualquer projeto](#kit-para-qualquer-projeto)** | Skills e guias para trabalhar melhor com o Claude Code: fazer uma conversa nova já saber o projeto, trazer documentação e artigos para dentro dele, e escrever guias conferidos na fonte oficial | Não: funciona dentro ou fora do container |

## O sandbox

O agente roda num container, com os arquivos do projeto pertencendo ao seu
usuário normal, não a `root`.

- O agente só enxerga o projeto aberto e as próprias configurações. Suas chaves
  SSH, navegador, documentos e outros projetos ficam fora do alcance.
- Arquivos criados dentro do container nascem com o seu dono no host:
  VS Code, Obsidian e git continuam funcionando normalmente.
- Login, configurações e memória dos agentes persistem entre sessões, nas
  mesmas pastas que uma instalação nativa usaria.

Isolamento não é invulnerabilidade: leia [o que o sandbox protege e o que
não protege](docs/guias/seguranca.md) antes de confiar nele para código de terceiros.

### O que vem na imagem

| Categoria | Inclui |
|---|---|
| Agentes | Claude Code, Codex CLI, Antigravity CLI (`agy`) |
| Linguagens | Python 3 + `uv`, Node.js 24 + pnpm/yarn/TypeScript, Rust + clippy/rustfmt + `cargo llvm-cov`/`cargo mutants`, C/C++ (`gcc`, `clang`, `cmake`) |
| Opcionais no build | Go (`WITH_GO=1`), Java + Maven (`WITH_JAVA=1`), Rust nightly (`WITH_RUST_NIGHTLY=1`) |
| Só seus | [`local/extra.sh`](local/README.md), fora do git |
| Navegador e desktop | Chromium headless (Puppeteer/Playwright), bibliotecas do Tauri v2, tela virtual (`xvfb-run`) |
| Utilitários | `git`, `rg`, `fd`, `jq`, `rsync`, `sqlite3`, `tmux`, `lsof`, `strace`, `pdftotext`, `ip`, `dig`, `nc`... |

É uma imagem grande (cerca de 9 GB no disco) de propósito: [por quê](docs/guias/filosofia-da-imagem.md).

### Instalação

**1. Docker.** Se ainda não tem, ver [Instalar o Docker](DOCUMENTACAO.md#instalar-o-docker).
**Não** coloque seu usuário no grupo `docker` ([motivo](DOCUMENTACAO.md#por-que-nao-usar-o-grupo-docker)):
o custo é digitar a senha do `sudo` ao abrir uma sessão.

**2. Clone e construa a imagem:**

```bash
git clone https://github.com/ost-devs/dev-sandbox ~/dev-sandbox
cd ~/dev-sandbox
sudo docker build -t dev-sandbox .
```

**3. Instale o comando `dev-docker`** como um link para o script do repositório.
Assim, um `git pull` já atualiza o script:

```bash
mkdir -p ~/.local/bin
ln -sf ~/dev-sandbox/dev-docker ~/.local/bin/dev-docker
ln -sf ~/dev-sandbox/paralelo ~/.local/bin/paralelo     # opcional: segunda conta do Claude
echo "$PATH" | grep -q "$HOME/.local/bin" && echo "ok" || echo 'falta: adicione export PATH="$HOME/.local/bin:$PATH" ao ~/.bashrc'
```

**4. Teste:**

```bash
mkdir -p ~/dev-sandbox-teste && cd ~/dev-sandbox-teste
dev-docker
touch teste.txt && exit
stat -c '%u:%g %n' teste.txt    # deve bater com: echo "$(id -u):$(id -g)"
```

### Uso

Abra um terminal na pasta do projeto (`cd ~/Dev/meu-projeto`, ou no gerenciador
de arquivos: botão direito na pasta → **Abrir no terminal**) e rode:

```bash
dev-docker
claude          # (ou codex, agy) dentro do container
```

<a id="atalho"></a>
**Atalho para os projetos do dia a dia.** Crie uma vez um comando só do
projeto (ex.`meu-site` é um nome que você escolhe), indicando a pasta dele:

```bash
dev-docker --atalho meu-site ~/Projetos/meu-site
```

ou, com o terminal já aberto na pasta (por `cd ~/Projetos/meu-site` ou por
**Abrir no terminal**), sem indicar a pasta:

```bash
dev-docker --atalho meu-site
```

Ele mostra a pasta que vai guardar e pede confirmação: confira antes de
digitar `s`. A partir daí, de qualquer lugar no terminal, sem precisar usar `cd`:

```bash
dev-docker-meu-site
```

ou, mais curto, `dd-meu-site` (é o mesmo comando).

Cuidados, como corrigir e o efeito na memória do Claude: [atalhos](DOCUMENTACAO.md#projeto-com-nome).

| Quero... | Como |
|---|---|
| Abrir outra pasta junto com o projeto | `dd-meu-site --pasta ~/libs/outra` (só leitura; `:rw` no fim para escrever). Guardar com apelido: `dd-meu-site --guardar-pasta outra ~/libs/outra` ([pastas extras](DOCUMENTACAO.md#pastas-extras)) |
| Abrir o site no navegador do host | `DEV_PORTS="5173" dev-docker` e o servidor em `0.0.0.0` ([guia](docs/guias/portas-e-sessoes-paralelas.md)) |
| Outro terminal no mesmo container | `sudo docker exec -it <nome-mostrado-ao-iniciar> bash` |
| Dois agentes no mesmo projeto | `claude --worktree <nome>` ([guia](docs/guias/portas-e-sessoes-paralelas.md#dois-agentes-no-mesmo-projeto)) |
| Usar outra conta do Claude ao mesmo tempo | `paralelo dev-docker` ou `paralelo dd-meu-site`, e `/login` na primeira vez ([guia](docs/guias/portas-e-sessoes-paralelas.md#outra-conta-do-claude-ao-mesmo-tempo)) |
| Retomar a conversa depois do `exit` ou do limite de uso | Reabra o projeto do mesmo jeito (mesmo caminho ou mesmo nome) e `claude --continue` ([guia](docs/claude-code/sessoes-e-persistencia.md)) |
| Não perder uma conversa importante (o Claude apaga as antigas em 30 dias) | `/rename`, `/export` e anote o ID ([guia](docs/claude-code/preservar-conversas.md)) |
| Atualizar os agentes | `sudo docker build --build-arg AGENTS_REFRESH=$(date +%s) -t dev-sandbox .` (agentes, imagem e host: [guia](docs/guias/atualizacao.md)) |
| Mexer em `.git/config` de dentro (ex.: `git remote add`) | `DEV_GIT_RW=1 dev-docker` ([por que é bloqueado](docs/guias/seguranca.md#a-ponte-mais-perigosa-código-que-roda-fora-do-container)) |

`exit` destrói o container. O projeto, os logins e os caches continuam no host.
Faça `git push` pelo terminal do host: as chaves SSH não entram no container.

### Instruções do ambiente para os agentes

O arquivo [`sandbox/AGENTS.md`](sandbox/AGENTS.md) explica ao agente onde ele
está: o que persiste, que não há `sudo`, como lidar com portas e com
ferramentas que faltam. Ele vai para dentro da imagem.

- **Claude Code:** carrega sozinho (a imagem o instala em `/etc/claude-code/CLAUDE.md`; [comprovado aqui](docs/aprendizados/2026-10-etc-claude-md-carrega-sozinho.md)).
- **Codex e agy:** acrescente uma linha ao arquivo global de instruções do
  agente no host (`~/.codex/AGENTS.md` e `~/.gemini/GEMINI.md`). Fora do
  container a condição é falsa e nada muda:

  ```markdown
  If the environment variable DEV_SANDBOX is 1, read /etc/dev-sandbox/AGENTS.md before starting any task.
  ```

### Na nuvem, sem Docker

Para usar o Claude Code pelo navegador ou pelo celular, numa VM da Anthropic,
com as mesmas ferramentas da imagem: crie um ambiente em
[claude.ai/code](https://claude.ai/code) com o setup script
[`nuvem/setup.sh`](nuvem/setup.sh). O passo a passo (script, rede, variáveis)
e as diferenças em relação ao Docker estão no guia
[Usar na nuvem](docs/guias/nuvem.md).

## Kit para qualquer projeto

Skills do Claude Code que você instala uma vez, na sua pasta pessoal, e usa
em todos os projetos ([instalação](utils/skills/README.md#instalar)):

| Skill | Para quê | Guia |
|---|---|---|
| `/montar-consultor` | Monta os arquivos que fazem uma conversa nova já saber o projeto: instruções, rules, um mapa, o `/consolidar` e, se o projeto depende de algo que muda rápido, um agente pesquisador | [Montar o consultor](docs/claude-code/montar-consultor.md) |
| `/mirrors` | Traz para o projeto, só para leitura e fora do git, o que o Claude precisa consultar: repositórios, sites de documentação e artigos da web | [Repositórios](docs/claude-code/mirrors.md), [sites](docs/claude-code/mirrors-de-sites.md), [artigos](docs/claude-code/mirrors-de-artigos.md) |
| `/estudar` | Transforma artigos (um, uma lista ou uma cadeia) em guias do seu projeto, conferindo números e versões na fonte oficial, e aprende com as suas correções | [Base de conhecimento](docs/claude-code/base-de-conhecimento.md) |

Junto vêm os guias sobre como o Claude Code funciona por dentro: o que vai
a cada pedido, o cache, [quanto custa uma sessão](docs/claude-code/por-baixo-dos-panos/quanto-custa.md),
o [limite de uso](docs/claude-code/limite-de-uso.md), memória, sessões e
modelo ([índice](docs/claude-code/README.md)).

**Este repositório usa o próprio kit:** tem consultor (`.claude/`), um
pesquisador que consulta a documentação oficial copiada em `mirrors/`, e
guias escritos com a `/estudar`. Serve de exemplo para o seu
([por que funciona assim](docs/claude-code/consultor-do-projeto.md)).

## Documentação

- [`CHANGELOG.md`](CHANGELOG.md): o que mudou em cada versão e como atualizar.
- [`DOCUMENTACAO.md`](DOCUMENTACAO.md): o *porquê* de cada decisão do script e do `Dockerfile`.
- [`docs/`](docs/README.md): guias do sandbox (segurança, backup, portas, imagem, atualização),
  do Claude Code ([índice](docs/claude-code/README.md)) e
  [aprendizados](docs/aprendizados/README.md) da comunidade.
