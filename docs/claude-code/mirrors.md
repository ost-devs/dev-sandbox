# Espelhar repositórios de fora

Este guia mostra **como** deixar outros repositórios (a documentação de uma
linguagem, a biblioteca que você estuda, os exemplos de outro projeto) dentro
do seu projeto, para o Claude ler sem buscar página por página na web. O
**porquê** está em [Trabalhar por projeto](./projetos.md#3-um-projeto-que-consulta-outros-repositórios).

Documentação de site, sem repositório git (como a do Claude Code): veja
[Espelhar sites de documentação](./mirrors-de-sites.md). Para artigos (páginas html), veja [Capturar artigos na web](./mirrors-de-sites.md).

Quem faz o trabalho é a skill `/mirrors`, que vem no dev-sandbox
([`utils/skills/mirrors/`](../../utils/skills/mirrors/SKILL.md)). Ela baixa
cada repositório para `mirrors/<nome>/` e anota de onde veio e em qual commit.

## O que você terá no fim

| Arquivo no seu projeto | O que é | Vai pro git? |
|---|---|---|
| `mirrors/mirrors.json` | A lista: de onde vem cada cópia, em qual commit e com qual licença | Sim |
| `mirrors/<nome>/` | A cópia. Sem `.git` e somente leitura | Não |
| `mirrors/<nome>/.mirror-commit` | O commit que está na cópia | Não |
| `.gitignore` | Ganha duas linhas: `/mirrors/*` e `!/mirrors/mirrors.json` | Sim |

A skill cria o `mirrors.json` e as linhas do `.gitignore` na primeira vez,
mesmo numa pasta que ainda não é repositório git: assim, depois do
`git init`, as cópias já ficam fora do primeiro commit.

Por que somente leitura e sem `.git`: o Claude não edita a cópia por engano
(a edição seria perdida na próxima atualização), e nenhum hook do git do
repositório de fora roda na sua máquina. Links simbólicos que apontam para
fora da cópia são apagados.

Quer trabalhar na cópia (grifar, anotar, criar notas ao lado)? Peça uma
cópia editável (`--writable`). A atualização mexe só no que você não tocou:
arquivo que você mudou ou criou fica como está, e a skill avisa com `kept`.

## 1. Instalar a skill (uma vez só)

A skill fica na sua pasta pessoal do Claude, então serve para todos os seus
projetos. Rode **no host**, trocando `~/dev-sandbox` pelo lugar onde você
clonou o dev-sandbox:

```bash
~/dev-sandbox/utils/skills/install-skill.sh mirrors
```

Vai só o que o Claude usa: o `SKILL.md`, os scripts e o Defuddle, que
captura artigos da web ([detalhes](./mirrors-de-artigos.md#1-o-defuddle-vem-com-a-skill)).
Os testes e o [README com as tabelas de uso](../../utils/skills/mirrors/README.md)
ficam no dev-sandbox.

Prefere instalar só num projeto, sem clonar o dev-sandbox, e ser avisado de
versão nova? Veja [Instalar e atualizar as skills](./atualizar-skills.md).

Para atualizar depois de um `git pull` no dev-sandbox, rode o mesmo comando
de novo.

Conferir: abra uma sessão nova do Claude em qualquer projeto e digite
`/mirr`. A skill deve aparecer na lista.

## 2. Escolher o modo

| Modo | Quando usar | Exemplo |
|---|---|---|
| **Fixo** (*pin*): guarda um commit | Código ou especificação que seus documentos citam. A versão só muda quando você pede | Uma biblioteca que você está portando |
| **Versão publicada** (*pin* com `@versão`): o commit da tag da versão | Você quer exatamente o que foi publicado (no npm, por exemplo), não o que veio depois | `lezer/common` na versão que outro pacote exige |
| **Sempre atualizado** (*follow*): o commit mais novo a cada atualização | Documentação que muda e que você quer sempre em dia | A documentação do Rust, o `.claude/` do dev-sandbox |

Na dúvida, fixe. Com cópia fixa, o `mirrors.json` diz exatamente o que o
Claude leu quando escreveu cada documento.

## 3. Adicionar

Fale normalmente, ou use `/mirrors`. A skill confere a licença antes de
baixar e a anota no `mirrors.json`; no terminal, informe-a com `--license`.

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Copiar um repositório, sempre atualizado | "espelhe https://github.com/rust-lang/book como rust-book, sempre atualizado" | `... --add rust-book <url> --follow` |
| Só uma parte de um repositório grande | "espelhe só a pasta `crates/editor` de https://github.com/zed-industries/zed como zed" | `... --add zed <url> --include crates/editor` |
| Vários repositórios da mesma organização, um por pacote | "espelhe common, lr e highlight de https://github.com/lezer-parser como o conjunto lezer" | `... --add lezer '<url>/{member}'` e `... --follow lezer/common lezer/lr lezer/highlight` |
| Um pacote na versão publicada | "fixe lezer/common na versão 1.5.2" | `... --pin lezer/common @1.5.2` |

O terceiro caso é um **conjunto** (*set*): uma entrada no `mirrors.json`
com o endereço `https://github.com/lezer-parser/{member}` e uma lista de
membros. Cada membro vira `mirrors/lezer/<membro>/`. Pedidos para o
conjunto inteiro ("deixe todo o lezer sempre atualizado") valem para todos
os membros de uma vez.

Na versão publicada, a skill procura a tag `1.5.2` ou `v1.5.2`. Se o
repositório não tiver a tag, ela para e avisa, em vez de pegar outro commit.

Workspace Rust com crates de licenças diferentes (o Zed, por exemplo): peça
para conferir a licença de cada crate. A skill põe `"license_check": "cargo"`
na entrada, e a cópia recusa toda pasta incluída cujo `Cargo.toml` tenha
licença fora da lista.

## 4. Revisar e fazer o commit

Confira no terminal do projeto:

```bash
git status
git diff mirrors/mirrors.json .gitignore
```

| Confira | Por quê |
|---|---|
| Só `mirrors/mirrors.json` e `.gitignore` aparecem no `git status` | As cópias não podem ir para o commit. Se aparecer `mirrors/<nome>/`, veja [problemas comuns](#problemas-comuns) |
| Cada entrada tem `license` | Copiar é permitido pela maioria das licenças; **usar** o código no seu projeto depende dela |
| O commit ou a tag é o que você queria | É a versão que seus documentos vão citar |

Faça o commit do `mirrors.json` junto com os documentos que citam a nova
versão. Assim cada commit do projeto diz qual versão das fontes ele cita.

## 5. No dia a dia

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Baixar tudo que está no `mirrors.json` (clonou o projeto em outra máquina) | `/mirrors` | `...` |
| Saber o que está faltando ou velho | `/mirrors check` | `... --check` |
| Desligar a atualização automática (ela se liga no primeiro uso) | "desligue a atualização automática da mirrors" | `... --no-hook` (religar: `--hook`) |
| Subir uma cópia fixa para a versão mais nova | `/mirrors pin rust-book` | `... --pin rust-book` |
| Cópia que você pode editar (grifar, anotar no Obsidian) | "capture este artigo como testes, editável: <url>" | `... --add testes <url> --web --writable` |
| Tirar uma cópia | `/mirrors remove rust-book` | `... --remove rust-book` |

Depois de fixar ou remover, faça commit do `mirrors.json`.

O `check` também avisa quando uma cópia fixa não é o commit da versão que o
seu `package.json` declara (o commit veio depois da publicação). Se você
queria a versão publicada, ele mostra o comando para fixá-la.

### Atualizar sem precisar lembrar

No primeiro uso da skill num projeto, ela põe um hook no
`.claude/settings.json` e avisa. Toda vez que uma sessão do Claude abre, ele
atualiza os espelhos em segundo plano, sem atrasar a conversa.

Para desligar, rode na pasta do projeto o comando que aparece no aviso. Com a
skill instalada em `~/.claude`, é este:

```bash
python3 ~/.claude/skills/mirrors/fetch_mirrors.py --no-hook
```

A escolha fica no `mirrors.json`, e o hook não volta sozinho. Para religar, use
`--hook`. O que ele faz com cada tipo de cópia:

| Tipo de cópia | O que o hook faz |
|---|---|
| Site de documentação | Baixa de novo se a última conferência tem mais de 24 horas (o `max_age` da entrada) |
| Repositório sempre atualizado (*follow*) | Pergunta ao servidor se há commit novo e só baixa se houver |
| Fixa (*pin*) | Nada: a versão só muda quando você pede |
| Artigo já capturado | Nada: só muda com `--refresh` |
| Qualquer uma que falte (projeto recém-clonado) | Baixa |

O hook não mostra erros (sem internet, por exemplo). Para conferir, use
`/mirrors check`. Faça commit do `.claude/settings.json` para valer para quem
clonar o projeto.

## Mais comandos

| Você quer | Peça ao Claude | Ou rode `python3 ~/.claude/skills/mirrors/fetch_mirrors.py ...` |
|---|---|---|
| Ver todas as opções | `/mirrors help` | `... --help` |
| Listar os espelhos | `/mirrors list` | `... --list` |
| Consultar as skills e agentes do dev-sandbox, sempre atualizados | "espelhe a pasta `.claude` de https://github.com/ost-devs/dev-sandbox como dev-sandbox, sempre atualizado" | `... --add dev-sandbox <url> --include .claude --follow` |
| Fixar na versão que o `package.json` do repositório declara | "fixe lezer/common na versão do package.json" | `... --pin lezer/common @package` |
| Fixar todos os membros de um conjunto no commit mais novo | `/mirrors pin lezer` | `... --pin lezer` |

## Problemas comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `/mirrors` não aparece | Skill não instalada em `~/.claude/skills/`, ou sessão aberta antes da instalação | Confira com `ls ~/.claude/skills/mirrors/SKILL.md` e abra uma sessão nova |
| `warning .gitignore: another rule overrides...` | Outra linha do `.gitignore` (por exemplo `mirrors/`) ignora também o `mirrors.json` | Apague essa linha e deixe só as duas da skill |
| `mirrors/<nome>/` aparece no `git status` | O `.gitignore` foi apagado ou editado | Rode `/mirrors` de novo: ele devolve as duas linhas |
| `Permission denied` ao apagar a cópia | A cópia é somente leitura de propósito | Use `/mirrors remove <nome>`. À mão: `chmod -R u+w mirrors/<nome> && rm -rf mirrors/<nome>` |
| `version 1.2.3 has no tag 1.2.3 or v1.2.3` | O repositório não criou tag para essa versão (comum quando o `package.json` já tem a próxima versão, ainda não publicada) | Escolha uma versão que tenha tag, ou fixe num commit |
| `unpinned <nome>` | O membro foi criado sem modo | `/mirrors pin <nome>` ou `/mirrors follow <nome>` |
| `refused ... license not in` | Num workspace Rust com `"license_check": "cargo"`, uma pasta incluída tem licença fora da lista | Tire a pasta do `include` ou, se a licença serve, acrescente-a em `license` |

## Base

Fatos do Claude Code conferidos na página oficial de
[skills](https://code.claude.com/docs/en/skills):

- skill pessoal em `~/.claude/skills/<nome>/` vale em todos os projetos;
- `${CLAUDE_SKILL_DIR}` aponta para a pasta da skill, e é assim que ela acha
  o script.

Comportamento do script testado num diretório sem `.git`, com um conjunto de
três repositórios do `lezer-parser` e tags com e sem `v` (git 2.39).

Conferido em outubro/2026 (Claude Code 2.1.310).
