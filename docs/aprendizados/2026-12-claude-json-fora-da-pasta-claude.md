# Duas contas do Claude: o que é da conta e o que não é

- **Data:** 2026-12
- **Ambiente:** dev-sandbox v0.5, Claude Code 2.1.339
- **Base:** evidência (teste no container em 2026-12-24) e documentação
  ([authentication](https://code.claude.com/docs/en/authentication), lida em 12/2026)

## Sintoma
Para usar uma segunda conta do Claude no container, não basta montar outra pasta no lugar do
`~/.claude`. O Claude guarda as coisas em dois lugares:

| O quê | Onde |
|---|---|
| Login, skills, settings, memórias, conversas | pasta `~/.claude/` |
| Conta logada, pastas confiáveis, MCPs pessoais | arquivo `~/.claude.json`, **fora** da pasta |

No container, o arquivo cai na home genérica (`~/.cache/dev-sandbox/home/`), que todos os
containers dividem. Trocar só a pasta deixaria as duas contas brigando pelo mesmo arquivo.

## Causa
O arquivo fica fora da pasta no uso normal do Claude, e o `dev-docker` não monta esse arquivo sozinho,
de propósito: o Claude regrava o arquivo trocando-o por um novo, e um bind mount de arquivo único quebra
com isso ([sessões e persistência](../claude-code/sessoes-e-persistencia.md#por-que-o-claudejson-fica-separado)).

## Solução
A variável `CLAUDE_CONFIG_DIR` indica a pasta de configuração do Claude. Com ela definida, o
`.claude.json` passa a ficar **dentro** dessa pasta. Teste feito no container:

```bash
CLAUDE_CONFIG_DIR=/caminho/vazio/cfg claude -p "oi"
# → "Not logged in · Please run /login"  (login separado)
# → cria /caminho/vazio/cfg/.claude.json  (o arquivo foi para dentro da pasta)
```

A documentação oficial recomenda essa variável para ter várias contas ao mesmo tempo, mas não diz com
todas as letras onde o `.claude.json` vai parar. Isso foi o teste que mostrou.

## Primeira versão: separava demais
A primeira versão do perfil (`~/.claude-paralelo` no lugar do `~/.claude`) separava a conta, mas também separava
tudo o resto: o perfil abria sem as conversas, sem as memórias e sem as skills. Não dava para continuar no
perfil uma tarefa que bateu no limite da outra conta, e as memórias iam se duplicar.

As conversas são arquivos em `~/.claude/projects/`, então dá para compartilhar entre as contas. O que é da
conta é o login (`.credentials.json`) e o `.claude.json`. A segunda versão separa só esses dois e liga o resto por links.

Ao usar, apareceu uma ressalva: a conversa não fica **presa** à conta, mas guarda qual conta a começou
(`accountUuid` e `organizationUuid` nas linhas do `.jsonl`). Ao retomar na outra conta, o Claude Code 2.1.339
pergunta "Esta sessão pertence a outra conta" e oferece copiar a conversa para a conta atual e continuar. A cópia
funciona. Não achamos esse comportamento descrito na documentação. Teste no
container (Claude Code 2.1.339): com `projects` como link para outra pasta, a conversa e uma memória gravada pelo
Write foram parar no destino do link. O Write recusa link para **arquivo**
([aprendizado](./2026-10-write-edit-recusam-symlink.md)), mas passa por uma pasta que é link.

## O que mudou no dev-sandbox
`paralelo dev-docker` (ou `DEV_CLAUDE_PROFILE=paralelo dev-docker`) usa a pasta
`~/.claude/dev-sandbox-profiles/paralelo/`, com login e `.claude.json` próprios e links para todo o resto do
`~/.claude`. O `dev-docker` define `CLAUDE_CONFIG_DIR` só nessa sessão
([guia](../guias/portas-e-sessoes-paralelas.md#outra-conta-do-claude-ao-mesmo-tempo)).

### Possibilidade para uma versão futura (não implementada)
A mesma variável também resolveria o caso da conta normal. Hoje o `.claude.json` da conta normal fica separado
do arquivo do host: o container pergunta de novo se você confia em cada pasta, e um MCP pessoal adicionado
de um lado não aparece do outro.

1. O `dev-docker` passaria `CLAUDE_CONFIG_DIR=/tmp/dev-home/.claude` sempre, não só com perfil.
   O `.claude.json` do container iria para dentro do `~/.claude` do host.
2. No host, `export CLAUDE_CONFIG_DIR=~/.claude` no `~/.bashrc`, para o Claude de fora do Docker
   ler o mesmo arquivo. Sem esse passo, dentro e fora continuam separados, só que em outro lugar.

O que falta decidir e testar no host antes: migrar o `~/.claude.json` atual para `~/.claude/.claude.json`
(sem isso, o Claude do host começa sem as pastas confiáveis e sem os MCPs), e conferir se outras ferramentas
que você usa (extensão do VS Code, scripts) também enxergam a variável.
