# Portas, apps gráficos e várias sessões ao mesmo tempo

## Portas: desligadas por padrão

Na v0.1 o script publicava portas fixas (3000, 5173, 8000, 8080). Isso trouxe
dois problemas:

- **Conflito com serviços do host.** O container não subia porque o
  Syncthing já ocupava a 8080 (`address already in use`). Trocar para
  `8090:8080` resolve o sintoma, mas é remendo.
- **Só um container por vez.** Duas sessões não podem publicar a mesma porta,
  então a segunda sessão falhava, mesmo em outro projeto.

Na v0.2 nenhuma porta é publicada, a não ser que você peça:

```bash
DEV_PORTS="5173" dev-docker                 # 127.0.0.1:5173 → 5173 do container
DEV_PORTS="5173 3000" dev-docker            # várias
DEV_PORTS="8090:8080" dev-docker            # porta 8090 no host → 8080 no container
```

As portas são sempre publicadas em `127.0.0.1`: só o seu computador enxerga,
não a rede Wi-Fi. Porta ocupada? Descubra quem está usando com
`ss -ltnp | grep :8080` (no host) e escolha outra.

**Você não precisa de porta para o agente testar.** Dentro do container,
`curl localhost:3000` e o Chromium headless funcionam sem nada publicado.
A porta serve só para **você** abrir no navegador do host.

### O servidor precisa escutar em `0.0.0.0`

Por padrão, servidores de desenvolvimento escutam só em `localhost` *de dentro*
do container, e a porta publicada não chega neles:

| Ferramenta | Comando |
|---|---|
| Vite | `npm run dev -- --host` |
| Next.js | `next dev -H 0.0.0.0` |
| FastAPI/uvicorn | `uvicorn app:app --host 0.0.0.0` |
| Python simples | `python -m http.server 8000 --bind 0.0.0.0` |

Depois, no navegador do host: `http://localhost:5173`.

## Ver o app rodando

| O que você quer ver | Como |
|---|---|
| Site/front-end | `DEV_PORTS` + servidor em `0.0.0.0`, abrir no navegador do host |
| O agente "ver" a tela | Ele mesmo usa Chromium headless/Playwright e tira screenshots, sem porta nenhuma |
| Janela do Tauri (ou outro app desktop) | O agente abre numa tela virtual (`xvfb-run`). Para **você** ver, veja as opções abaixo |

### App desktop (Tauri): as opções reais

O agente consegue abrir o app sozinho, numa tela virtual que só existe dentro do
container: `xvfb-run -a <comando>`. Serve para testar se a janela abre e fecha, sem
expor a sua tela. Para o agente ver o resultado, `import -window root tela.png`
(ImageMagick), rodado dentro do mesmo `xvfb-run`, salva a tela numa imagem. Para você ver e usar a janela:

1. **Rodar `tauri dev` no host, depois de revisar o diff.** É o mais prático:
   o agente programa e valida no container (`cargo check`, `cargo test`,
   `npm run build`), e você roda a janela no host. Mas é **código do agente
   rodando fora do sandbox**: `build.rs`, scripts do `package.json` e a config do
   Tauri executam com o seu usuário. Num projeto seu, revisando o que mudou, é
   aceitável. Num repositório de terceiros, não. Ver [segurança](./seguranca.md#a-ponte-mais-perigosa-código-que-roda-fora-do-container).
2. **Só o front-end no navegador**, com `DEV_PORTS`. Funciona para o visual;
   botões que chamam o Rust (`invoke`) não respondem fora da janela do Tauri.
3. **Repassar a tela do host para o container (X11/Wayland).** Não recomendado:
   com acesso ao servidor gráfico, um processo consegue capturar o que você
   digita e o que aparece em qualquer janela. Desfaz o isolamento que o projeto
   existe para dar.

## Várias sessões ao mesmo tempo

### Projetos diferentes

Abra um terminal por projeto e rode `dev-docker` (ou `dev-docker-<nome>`) em cada. Cada container ganha
um nome próprio (`dev-<repo-ou-nome>-<número>`), mostrado ao iniciar. Se mais de um
precisar de porta, use portas diferentes.

Montado no caminho real ou com um `--nome` próprio, cada projeto tem memória e
histórico próprios no Claude Code ([por quê](../claude-code/memoria-e-instrucoes.md#3-memória-dentro-do-dev-sandbox)).

### Outro terminal no mesmo container

Para rodar um servidor numa aba e o agente em outra, por exemplo:

```bash
sudo docker exec -it dev-meu-projeto-12345 bash     # o nome aparece ao iniciar
sudo docker ps --filter name=dev-                   # ou liste os que estão rodando
```

O `exec` entra com o mesmo usuário e as mesmas pastas da sessão original.
Quando a sessão original faz `exit`, o container fecha para todo mundo.

### Dois agentes no mesmo projeto

Dois agentes editando a mesma pasta ao mesmo tempo vão pisar um no outro
(um roda os testes no meio da edição do outro, os dois mexem no mesmo
arquivo). Dê a cada um a sua cópia de trabalho com **git worktree**:

```bash
claude --worktree nova-tela        # cria .claude/worktrees/nova-tela num branch próprio
```

- O worktree fica **dentro** do repositório, então já está montado no container.
  Coloque `.claude/worktrees/` no `.gitignore`.
- Evite `git worktree add ../outra-pasta`: um container aberto nessa outra pasta
  não enxerga o `.git` do repositório principal, e o git quebra lá dentro.
- Se o git reclamar de não conseguir gravar a config ao criar o worktree, rode
  essa sessão com `DEV_GIT_RW=1` (ver [segurança](./seguranca.md)).

Cada agente pode estar no mesmo container (via `exec`) ou num container
separado: o `~/.claude` compartilhado suporta várias sessões simultâneas.

### Outra conta do Claude ao mesmo tempo

Para usar uma segunda conta do Claude (por exemplo, quando a primeira bateu no limite de uso),
abra o container com o comando `paralelo` na frente. No **host**:

```bash
paralelo dev-docker          # pasta onde o terminal está
paralelo dd-meu-site         # funciona com qualquer atalho
```

O `paralelo` é só um atalho para `DEV_CLAUDE_PROFILE=paralelo dev-docker`. Para instalar, uma vez, no host:

```bash
ln -sf ~/dev-sandbox/paralelo ~/.local/bin/paralelo
```

Dentro do container, na primeira vez, rode `claude` e faça `/login` com a outra conta. Depois disso, o
`paralelo` já abre logado nela.

**Só a conta muda.** Os projetos, as conversas, as memórias, as skills e as settings são os mesmos
nas duas contas. Bateu o limite no meio de uma tarefa? No Claude, `/exit`; saia do container e continue
com a outra conta:

```bash
paralelo dd-meu-site         # no host
claude --continue            # no container: retoma a mesma conversa
```

A conversa guarda a conta que a começou. Ao retomar na outra conta, o Claude pergunta
"Esta sessão pertence a outra conta":

| Opção | O que faz |
|---|---|
| **Copiar para <a outra conta> e continuar**, depois **Continue** | Use esta. Cria uma cópia da conversa na conta atual e segue dela. A original fica como estava |
| Alterar login | **Evite.** Faz login de novo neste perfil, e o `paralelo` pode acabar ligado à conta errada |
| Sair do Claude Code | Fecha sem fazer nada |

O aviso da cópia diz que o histórico, inclusive os arquivos que o Claude leu, passa a ser compartilhado com a
outra conta. Entre duas contas suas, isso não muda nada. Pense duas vezes se uma das contas for de uma empresa.
Cada troca deixa uma cópia a mais no `/resume`.

| | `dev-docker` | `paralelo dev-docker` |
|---|---|---|
| Login | sua conta de sempre | a outra conta (`/login` uma vez) |
| Conversas, memórias, skills, settings | `~/.claude` | as mesmas, do `~/.claude` |
| `~/.claude.json` (pastas confiáveis, MCPs pessoais) | na home do container | próprio da conta |
| Uso em `/usage` e sessões em segundo plano (`claude --bg`) | da conta | da conta |

- As duas contas rodam ao mesmo tempo, em containers separados. Num container aberto com `paralelo`,
  outro terminal (`sudo docker exec`) também usa a outra conta.
- Na outra conta, cada projeto pergunta uma vez se você confia na pasta, e os MCPs adicionados com
  `claude mcp add` (escopo de usuário) precisam ser adicionados de novo. Isso fica no `.claude.json`, que é da conta.
- Logo depois da troca, a primeira mensagem tende a gastar mais do limite: o cache de prompt não passa de uma conta
  para a outra (dedução, não medido).
- Quer uma terceira conta? Use a variável com outro nome: `DEV_CLAUDE_PROFILE=outra dev-docker`. O nome é livre
  (letras minúsculas, números, `-` e `_`).

**Como funciona.** O perfil é a pasta `~/.claude/dev-sandbox-profiles/paralelo/`. Ela guarda só o login e o
estado ligado à conta. Todo o resto são links para o `~/.claude`, refeitos a cada abertura. O `dev-docker` diz
ao Claude que a pasta de configuração é essa (`CLAUDE_CONFIG_DIR`). Se algum link virar arquivo comum (por
exemplo, o `settings.json` regravado pelo Claude), o `dev-docker` avisa ao abrir; compare os dois e apague o do
perfil. A pasta fica fora do backup em git do `~/.claude`, se você usa o `.gitignore` do
[guia de backup](./backup-e-git.md).

Por que o `.claude.json` precisa de cuidado: [aprendizado](../aprendizados/2026-12-claude-json-fora-da-pasta-claude.md).
Conferido em 12/2026 (Claude Code 2.1.339); a ideia vem da [documentação oficial](https://code.claude.com/docs/en/authentication).
