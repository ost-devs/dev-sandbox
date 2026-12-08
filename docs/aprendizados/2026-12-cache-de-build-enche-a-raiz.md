# Disco cheio de novo: o cache de build do Docker não tem teto

- **Data:** 2026-12
- **Ambiente:** Linux Mint 22.3, `/` de 92 GB e `/home` separada, Docker com snapshotter do containerd
- **Base:** evidência (`docker system df` no host em 08/12/2026, antes e depois da limpeza)
  e documentação (código do Docker, [`gc.go`](https://github.com/moby/moby/blob/master/daemon/internal/builder-next/worker/gc.go),
  e a página de [garbage collection](https://docs.docker.com/build/cache/garbage-collection/), lidos em 12/2026)

## Sintoma
Dois meses depois da [limpeza do Timeshift](./2026-10-disco-cheio-timeshift-docker.md),
que deixou a raiz com 58 GB livres, sobravam só 19,6 GB.

## Causa
```text
69G    /
56G    /var/lib
12G    /usr

TYPE            TOTAL     ACTIVE    SIZE      RECLAIMABLE
Images          1         1         9.137GB   0B (0%)
Build Cache     81        0         50.5GB    39.82GB
```

A imagem ocupava 9 GB e o **cache de build ocupava 50 GB**. Era o cache de vários
rebuilds de novembro: troca da base para Debian 13, Rust nightly e as correções
do Chromium. O Timeshift não tinha culpa desta vez: os snapshots já estavam na
partição da `/home`.

O Docker limpa o cache de build sozinho, mas, sem configuração, usa limites
proporcionais ao disco:

| Limite padrão | Numa raiz de 92 GB |
|---|---|
| Cache máximo: 80% do disco | ~74 GB |
| Espaço livre mínimo: 20% do disco | ~19 GB |
| Cache que nunca é apagado: 10% do disco | ~10 GB |

A limpeza automática só agiria quando a raiz chegasse a uns 19 GB livres.
Bate com os 19,6 GB que sobravam, mas é uma dedução: não vimos a limpeza
acontecer. Esses limites fazem sentido num disco só para o Docker. Numa
raiz pequena dividida com o sistema, eles deixam o cache tomar o disco.

A limpeza de outubro (`docker builder prune --filter until=96h`) resolveu
aquele momento, mas não impediu o cache de voltar a crescer.

## Solução
1. `sudo docker builder prune` (tudo): a raiz voltou a 59,4 GB livres.
2. Teto permanente em `/etc/docker/daemon.json` (Docker 28 ou mais novo):
   `defaultMaxUsedSpace` 20 GB, `defaultMinFreeSpace` 20 GB e
   `defaultReservedSpace` 10 GB, dentro de `"builder": {"gc": {...}}`.
   Depois, `sudo systemctl restart docker`. Passo a passo no
   [guia](../guias/filosofia-da-imagem.md#limitar-o-cache-de-vez-recomendado).

Até o Docker 27, a opção era `defaultKeepStorage`. No 28, ela passou a
valer como `defaultReservedSpace`: sozinha, ainda funciona como teto, mas
as três opções novas deixam claro o que cada limite faz.

## O que mudou no dev-sandbox
Só documentação. O [guia da imagem](../guias/filosofia-da-imagem.md#onde-a-imagem-ocupa-espaço-no-seu-disco)
ganhou como descobrir o que enche a raiz (`du -x`), uma limpeza que guarda o
cache da imagem atual (`--keep-storage`) e o teto permanente no `daemon.json`.
