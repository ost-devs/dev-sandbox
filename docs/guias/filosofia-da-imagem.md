# Imagem completa ou enxuta? E onde ela ocupa espaço

## A escolha: completa por padrão

A v0.1 começava pequena e ia crescendo conforme faltava algo. Na prática isso
custava caro de um jeito que não aparece:

- O agente **não avisa** quando falta uma ferramenta. Sem `rsync`, ele escreve
  um script Python para copiar arquivos. Sem `sqlite3`, improvisa outro. Funciona,
  mas gasta tokens, tempo e às vezes erra.
- Cada descoberta exige editar o `Dockerfile`, reconstruir e reabrir a sessão.

Para um ambiente de **agentes de IA**, alguns GB a mais de imagem custam menos
do que essa fricção. A imagem já vem com: Python + `uv`, Node 24 + pnpm/yarn/TS,
Rust + clippy/rustfmt + cobertura e testes de mutação, C/C++ (`clang`, `cmake`), Chromium headless, as
bibliotecas do Tauri v2, e os utilitários que agentes usam sem pedir (`rsync`,
`sqlite3`, `lsof`, `ip`, `dig`, `nc`, `tmux`, `bc`...). Ocupa cerca de 9 GB no
disco: 9,1 GB medidos em 12/2026 (Debian 13, com o Rust nightly opcional), pelo
`docker system df`.

### Linguagens que nem todo mundo usa

Go e Java ficam desligados e ligam no build, sem editar o arquivo:

```bash
sudo docker build --build-arg WITH_GO=1 --build-arg WITH_JAVA=1 -t dev-sandbox .
```

O Rust nightly segue o mesmo caminho: `--build-arg WITH_RUST_NIGHTLY=1` (com `llvm-tools`, `miri` e `rust-src`).
Na nuvem, o mesmo nome: `curl ... | WITH_RUST_NIGHTLY=1 bash` ([guia](nuvem.md#1-setup-script)).

Para outra linguagem (PHP, Ruby, .NET...), siga o mesmo padrão: um `ARG WITH_X=0`
e um `RUN if [ "$WITH_X" = "1" ]; then ...; fi`. Se for útil para mais gente,
mande um PR.

### Ferramentas só suas: `local/extra.sh`, não uma branch

Uma branch pessoal com o seu `Dockerfile` obriga a lembrar de trocar de branch
e a trazer a `main` para ela a cada atualização. Em vez disso, ponha os
comandos em `local/extra.sh`: o git ignora o arquivo e o build roda ele no fim
([como](../../local/README.md)). São as mesmas linhas do setup script da
nuvem, então um arquivo serve aos dois lugares.

A regra para todo mundo: **só seu vai em `local/extra.sh`; útil para todos vai
em PR** no `Dockerfile` e no `nuvem/setup.sh`.

### Quando faz sentido enxugar

- Disco realmente apertado (ver abaixo antes: o problema pode ser outro).
- Você não usa Tauri nem testes de navegador: o bloco do Chromium/Tauri é o maior.
- Vai rodar em CI ou num servidor, onde tempo de download importa.

### Como o agente ajuda a completar a imagem

O [`sandbox/AGENTS.md`](../../sandbox/AGENTS.md) pede que, quando faltar uma
ferramenta de sistema que teria ajudado, o agente diga isso no fim da resposta e
anote uma linha em `~/.dev-sandbox/feedback.md` (no host:
`~/.cache/dev-sandbox/home/.dev-sandbox/feedback.md`). De tempos em tempos, leia
esse arquivo, decida o que entra no `Dockerfile` e registre em
[`docs/aprendizados/`](../aprendizados/) o que for interessante.

## Onde a imagem ocupa espaço no seu disco

As imagens **não** ficam na sua home. Com o Docker atual (snapshotter do
containerd), ficam em `/var/lib/containerd`, na partição do sistema. Quem
instalou o Linux com `/` pequeno e `/home` separado (ex.: 100 GB + o resto)
sente isso primeiro.

### Descobrir o que está enchendo

Rode no host (no terminal normal, fora do `dev-docker`):

```bash
df -h /                                              # quanto sobra na raiz
sudo du -xh --max-depth=2 / 2>/dev/null | sort -rh | head -20   # o que ocupa a raiz
sudo docker system df                                # imagens, containers, cache de build
```

O `-x` faz o `du` ficar só na partição da raiz e não entrar na `/home`, se
ela for outra partição. Se `/var/lib` aparece no topo, o `docker system df`
mostra quanto daquilo é do Docker. Um exemplo real:

```text
TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          1         1         9.137GB   0B (0%)
Build Cache     81        0         50.5GB    39.82GB
```

A imagem tinha 9 GB e o **cache de build tinha 50 GB**. Quase sempre o
culpado é o cache, não a imagem.

### Limpar

```bash
sudo docker image prune                        # imagens sem nome (<none>) de builds anteriores
sudo docker builder prune --keep-storage 15GB  # guarda os 15 GB usados por último, apaga o resto
```

O `--keep-storage` guarda o cache usado mais recentemente, que é o da imagem
atual. Assim a próxima [atualização dos agentes](atualizacao.md#2-só-os-agentes)
continua rápida. Para apagar tudo, use `sudo docker builder prune`: libera mais
espaço, a imagem continua funcionando, mas o próximo build refaz tudo.

Evite `--filter until=96h`: se o último build tiver mais de 4 dias, ele apaga
também o cache da imagem atual.

### Limitar o cache de vez (recomendado)

Limpar resolve hoje, mas o cache volta a crescer a cada rebuild. O Docker
tem uma limpeza automática do cache. **Sem configuração, ela só age quando o
disco fica com menos de 20% livre**, e ainda deixa o cache chegar a 80% do
disco. Isso faz sentido num disco só para o Docker, mas numa raiz de 92 GB
deixa o cache ocupar o espaço até sobrarem uns 19 GB. Os valores estão no
[código do Docker](https://github.com/moby/moby/blob/master/daemon/internal/builder-next/worker/gc.go),
conferido em 12/2026.

Para pôr um teto, no host:

1. Veja a versão do Docker: `sudo docker version --format '{{.Server.Version}}'`.
2. Veja se o arquivo de configuração já existe: `cat /etc/docker/daemon.json`.
3. Crie o arquivo (se não existir) ou acrescente a chave `"builder"` dentro
   das chaves `{ }` que já estão lá (`sudo nano /etc/docker/daemon.json`).

   Docker 28 ou mais novo:

   ```json
   {
     "builder": {
       "gc": {
         "enabled": true,
         "defaultReservedSpace": "10GB",
         "defaultMaxUsedSpace": "20GB",
         "defaultMinFreeSpace": "20GB"
       }
     }
   }
   ```

   | Opção | O que faz |
   |---|---|
   | `defaultMaxUsedSpace` | Teto: o cache passa disso, o Docker apaga o que foi usado há mais tempo |
   | `defaultMinFreeSpace` | Se o disco ficar com menos que isso livre, apaga mais cache |
   | `defaultReservedSpace` | Piso: nunca apaga abaixo disso, para o próximo build continuar rápido |

   Docker 27 ou mais antigo: use só `"defaultKeepStorage": "20GB"` no lugar das
   três linhas `default...`.

4. Confira se o arquivo está certo, **antes** de reiniciar:
   `sudo dockerd --validate --config-file /etc/docker/daemon.json`
   (deve responder `configuration OK`).
5. Saia de todas as sessões `dev-docker` e reinicie o Docker, porque essa
   opção não recarrega sozinha: `sudo systemctl restart docker`.
6. Confira: `sudo docker buildx inspect default` deve mostrar `Max Used Space:`
   com o valor que você pôs.

A limpeza roda sozinha depois dos builds. O cache pode passar do teto
durante um build e volta ao limite logo depois. O cache compartilhado
com a imagem em uso não entra na conta.

Fontes: [garbage collection do cache](https://docs.docker.com/build/cache/garbage-collection/)
e o [exemplo de `daemon.json` do `dockerd`](https://github.com/moby/moby/blob/master/docs/reference/dockerd.md#daemon-configuration-file),
conferidos em 12/2026 (Docker 28 trocou `defaultKeepStorage` pelas três opções acima).
O caso real está [neste aprendizado](../aprendizados/2026-12-cache-de-build-enche-a-raiz.md).

### Se o Timeshift estiver ligado: exclua o Docker dele

O Timeshift copia a raiz do sistema, **incluindo `/var/lib/containerd`**, a
cada snapshot. Cada rebuild da imagem vira GB a mais nos snapshots. Num caso
real, 29 GB de 49 GB de snapshots eram cópias do Docker
([o aprendizado completo](../aprendizados/2026-10-disco-cheio-timeshift-docker.md)).
Em Configurações → Filtros, adicione:

```text
/var/lib/containerd/**
/var/lib/docker/**
```

Digite sem espaço no começo: com espaço, o filtro não pega.

### Mover os dados do Docker para a partição da home (opcional)

Se a raiz é pequena e a home tem espaço, dá para mudar onde o Docker guarda
tudo. É mexer no sistema: faça com calma e com backup.

```bash
sudo systemctl stop docker docker.socket containerd
sudo mkdir -p /home/docker-data
sudo rsync -aHAX /var/lib/containerd/ /home/docker-data/containerd/
sudo rsync -aHAX /var/lib/docker/ /home/docker-data/docker/
```

Depois:

- em `/etc/containerd/config.toml`, a linha `root = "/home/docker-data/containerd"`
  (se o arquivo não existir: `containerd config default | sudo tee /etc/containerd/config.toml`);
- em `/etc/docker/daemon.json`: `{ "data-root": "/home/docker-data/docker" }`.

```bash
sudo systemctl start containerd docker
sudo docker images             # a imagem continua lá?
```

Só apague as pastas antigas em `/var/lib` depois de testar uma sessão
`dev-docker` completa.
