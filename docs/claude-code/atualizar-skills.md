# Instalar e atualizar as skills num projeto

Este guia responde: como levar as skills do dev-sandbox para um projeto, saber
em qual versão cada uma está, receber as novas e voltar atrás quando uma
mudança não agrada.

Quem faz o trabalho é a skill
[`/update-skills`](../../utils/skills/update-skills/SKILL.md). Não precisa
clonar o dev-sandbox: só de `git`, `python3` e internet (e do Node.js, para a
`mirrors` capturar artigos da web).

## 1. Instalar

Na pasta do projeto, no host ou no container, trocando `mirrors` pelas skills
que você quer (várias, separadas por espaço):

```bash
curl -fsSL https://raw.githubusercontent.com/ost-devs/dev-sandbox/main/utils/skills/update-skills/update_skills.py | python3 - add mirrors
```

| O que aparece no projeto | O que é |
|---|---|
| `.claude/skills/<nome>/` | A skill pronta, sem testes nem evals |
| `.claude/skills/update-skills/` | A skill que cuida das atualizações |
| `.claude/dev-sandbox-skills.json` | A lista: versão (commit) e modo de cada skill |
| `.claude/settings.json` | Ganha um hook que procura versão nova. O que já havia ali fica |

Faça commit da pasta `.claude/`: quem clonar o projeto recebe as mesmas
skills, na mesma versão.

Para instalar em todos os seus projetos (`~/.claude`), acrescente `--global`
no fim do comando.

Se a skill já estava lá, copiada à mão de qualquer versão do dev-sandbox, ela é
atualizada. Se o conteúdo não é de nenhuma versão (você editou, ou é outra skill
com o mesmo nome), nada muda: ele avisa, e `--force` substitui.

## 2. Escolher o modo de cada skill

| Modo | O que acontece quando sai versão nova | Como escolher |
|---|---|---|
| **Perguntar** (`ask`, o padrão) | O Claude conta o que muda e pergunta: atualizar, ver as diferenças ou pular | `/update-skills mode mirrors ask` |
| **Sozinha** (`auto`) | Atualiza e avisa o que mudou | `/update-skills mode mirrors auto` |
| **Fixa** (`pin`) | Nada | `/update-skills pin mirrors` |

O hook roda quando uma sessão do Claude abre e só consulta o GitHub se a última
consulta tem mais de 24 horas (o `max_age` do `dev-sandbox-skills.json`). Nesse
dia, a primeira resposta espera a consulta, que costuma levar poucos segundos.

No modo `auto`, instruções e scripts novos entram no projeto sem você ler
antes. Use só com um repositório em que você confia.

## 3. No dia a dia

| Você quer | Peça ao Claude | Ou rode `python3 .claude/skills/update-skills/update_skills.py ...` |
|---|---|---|
| Procurar versão nova agora | `/update-skills check` | `... check` |
| Ver o que mudou antes de decidir | `/update-skills diff mirrors` | `... diff mirrors` |
| Atualizar uma, ou todas | `/update-skills update mirrors`, `/update-skills update` | `... update mirrors`, `... update` |
| Não querer esta versão, só as próximas | `/update-skills skip mirrors` | `... skip mirrors` |
| Ver as versões que existem | `/update-skills versions mirrors` | `... versions mirrors` |
| Voltar para uma versão e ficar nela | `/update-skills pin mirrors 112ff6e` | `... pin mirrors 112ff6e` |
| Voltar a receber versões novas | `/update-skills mode mirrors ask` | `... mode mirrors ask` |
| Ver o que está instalado | `/update-skills status` | `... status` |
| Instalar outra | `/update-skills add token-economy` | `... add token-economy` |
| Tirar uma | `/update-skills remove mirrors` | `... remove mirrors` |
| Desligar as atualizações e o hook | `/update-skills remove update-skills` | `... remove update-skills` |

Para as skills de `~/.claude`, acrescente `--global`.

## O que é uma versão

É o último commit do dev-sandbox (branch `main`) que mudou algo que vai para o
seu projeto. Uma mudança só nos testes ou no README da skill não conta.

**Você editou a skill no projeto?** A atualização não passa por cima: ela lista
os arquivos mudados e para, mesmo no modo `auto`. Com `--force`, a sua edição é
substituída.

## Problemas comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| Nunca aparece aviso de versão nova | O hook não mostra erros (sem internet, por exemplo) | `/update-skills status` mostra a última consulta; `/update-skills check` consulta agora |
| `kept ... changed here` | Arquivos da skill mudaram no projeto | Veja com `diff`; `--force` descarta a sua mudança |
| `exists and is no version of the source` | Já havia uma skill com esse nome, sua ou editada | Confira se é sua. `--force` substitui |
| A `mirrors` não captura artigos num projeto recém-clonado | O `node_modules` dela não vai para o git | `npm ci --prefix .claude/skills/mirrors --ignore-scripts` |

## Por que não um plugin

O Claude Code tem [plugins](https://code.claude.com/docs/en/plugins/install),
que também instalam skills e podem atualizá-las sozinhos. Para este caso faltam
três coisas: a atualização automática é ligada por marketplace inteiro, não por
skill; não encontramos na documentação um passo que mostre as mudanças e
pergunte; e os nomes mudam (`/plugin:skill` no lugar de `/skill`).

## Base

Conferido na documentação oficial: [hooks](https://code.claude.com/docs/en/hooks)
(`SessionStart`, `systemMessage`, `additionalContext`, `reloadSkills`) e
[plugins](https://code.claude.com/docs/en/plugins/install). O script tem
[testes](../../utils/skills/update-skills/tests/test_update_skills.py) sem
internet. Dezembro/2026.
