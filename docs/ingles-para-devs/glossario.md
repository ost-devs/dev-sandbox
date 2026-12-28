# Glossário

Nomes e comandos em inglês das skills do dev-sandbox. A pronúncia é aproximada, escrita como se
lê em português.

## install-skill

Script que [instala uma skill pronta](../../utils/skills/README.md#instalar) no seu `.claude`.

| Inglês | Pronúncia | Significa | No script |
|---|---|---|---|
| **install** | *ins-tól* | instalar | o que ele faz: copia a skill e as dependências dela |
| **skill** | *skíl* | habilidade | um conjunto de instruções (e scripts) que o Claude usa quando precisa |
| **install-skill** | *ins-tól skíl* | instalar skill | o nome do script: `utils/skills/install-skill.sh mirrors` |

## update-skills

Skill que [instala e atualiza as skills num projeto](../claude-code/atualizar-skills.md).

| Inglês | Pronúncia | Significa | Na skill |
|---|---|---|---|
| **update** | *âp-dêit* | atualizar | `update mirrors`: instala a versão mais nova |
| **update-skills** | *âp-dêit skíls* | atualizar skills | o nome da skill: `/update-skills` |
| **add** | *éd* | acrescentar | `add mirrors`: instala uma skill |
| **check** | *tchék* | conferir | `check`: procura versão nova agora |
| **diff** | *dif* | diferença | `diff mirrors`: mostra o que muda entre a sua versão e a nova |
| **skip** | *skip* | pular | `skip mirrors`: não oferece mais esta versão, só as próximas |
| **version** | *vâr-jon* | versão | `versions mirrors`: lista as versões que existem |
| **pin** | *pin* | fixar (alfinete) | `pin mirrors 112ff6e`: volta para essa versão e fica nela |
| **mode** | *môud* | modo | `mode mirrors auto`: como a skill se atualiza |
| **ask** | *ésk* | perguntar | modo que pergunta antes de atualizar |
| **auto** | *ó-tou* | automático | modo que atualiza sozinho e avisa |
| **force** | *fórs* | forçar | `--force`: substitui mesmo o que você editou |

## Ambiente na nuvem

Os campos que você preenche em claude.ai/code para [usar o dev-sandbox na nuvem](../guias/nuvem.md).

| Inglês | Pronúncia | Significa | Onde aparece |
|---|---|---|---|
| **environment** | *en-vái-ron-ment* | ambiente | a configuração que as sessões na nuvem usam: script, rede e variáveis |
| **setup script** | *sé-tâp scrípt* | script de preparação | o campo onde vai o `curl ... nuvem/setup.sh \| bash`; roda antes da sessão abrir |
| **network access** | *nét-uórk ék-sés* | acesso à rede | escolha **Limited** |
| **limited** | *lí-mi-ted* | limitado | só os domínios da lista padrão e os que você liberar |
| **allowed domains** | *a-láud do-mêins* | domínios permitidos | onde você libera um site que o projeto precisa, um por linha |
| **package managers** | *pé-quedj mé-na-djers* | gerenciadores de pacotes | npm, pip, cargo...; **Allow package managers** libera os registros deles |
| **environment variables** | *en-vái-ron-ment vé-ri-a-bous* | variáveis de ambiente | `NOME=valor`, uma por linha, sem espaço antes |
| **network secrets** | *nét-uórk sí-crets* | segredos de rede | onde guardar uma chave de API sem que a sessão a veja |

## share-memories

Skill que [compartilha memórias entre projetos](../claude-code/compartilhar-memorias.md).

| Inglês | Pronúncia | Significa | Na skill |
|---|---|---|---|
| **share** | *xér* | compartilhar | `share dev <memória>`: leva a memória para o grupo `dev` |
| **memories** | *mé-mo-ris* | memórias | as anotações que o Claude guarda sozinho sobre você e o projeto |
| **share-memories** | *xér mé-mo-ris* | compartilhar memórias | o nome da skill: `/share-memories` |
| **shared** | *xérd* | compartilhada(s) | `~/.claude/shared-memories/`: a pasta com a cópia única de cada memória; `_(shared, group dev)_` no fim da linha do índice |
| **group** | *grup* | grupo | `group dev --add ...`: cria o grupo ou põe projetos nele |
| **groups** | *grups* | grupos | `groups.json`: o arquivo que diz quais projetos estão em cada grupo |
| **all** | *ól* | todos | nome sugerido para o grupo com todos os projetos (`group all --add '*'`) |
| **status** | *stei-tus* | situação | `status`: mostra grupos, projetos, memórias e o que está fora do lugar |
| **unshare** | *ân-xér* | deixar de compartilhar | `unshare dev/x.md`: tira a memória do grupo |
| **keep** | *kip* | manter, ficar com | `--keep -ferrum`: ao tirar do grupo, uma cópia fica no projeto ferrum |
| **move** | *múv* | mover | `move all dev/x.md`: passa a memória do grupo `dev` para o `all` |
| **line** | *láin* | linha | `line dev/x.md`: mostra ou muda a linha da memória no `MEMORY.md` |
| **title** | *tái-tou* | título | `--title "..."`: o texto entre colchetes na linha do índice |
| **summary** | *sâ-ma-ri* | resumo | `--summary "..."`: o texto depois do travessão na linha do índice |
| **add** | *éd* | acrescentar | `--add -ferrum`: põe o projeto no grupo |
| **remove** | *ri-múv* | tirar | `--remove -ferrum`: tira o projeto do grupo |
| **delete** | *di-lít* | apagar | `group dev --delete`: apaga um grupo vazio |
| **sync** | *sínc* | sincronizar | `sync`: refaz links e índices depois de uma mudança à mão |
| **project** | *pró-djekt* | projeto | `--project -ferrum`: só neste projeto |
| **install** | *ins-tól* | instalar | `install`: acrescenta os hooks ao `settings.json` |
| **dry run** | *drai rân* | ensaio, "a seco" | `--dry-run`: mostra o que faria, sem mudar nada |
| **hook** | *húk* | gancho | comando que o Claude Code roda sozinho em certos momentos (depois de editar um arquivo, no início da sessão) |
| **start / end** | *start / énd* | início / fim | marcam o bloco gerado no `MEMORY.md` (`share-memories:start`) |
| **conflict** | *cón-flikt* | conflito | um projeto tem um arquivo próprio com o mesmo nome de uma memória do grupo |
| **pending** | *pén-din* | pendente | o que `status` acha fora do lugar |
| **missing** | *mí-sin* | faltando | `-ferrum: missing x.md`: o link ainda não está lá |
| **stale link** | *steil link* | link velho | link para uma memória que saiu do grupo |

## token-economy

Skill que ajuda o Claude a chegar ao mesmo resultado gastando menos tokens.

| Inglês | Pronúncia | Significa | Na skill |
|---|---|---|---|
| **token** | *tô-ken* | pedaço de texto que o modelo lê ou escreve | a unidade que se paga e que enche o contexto |
| **economy** | *i-kó-no-mi* | economia | o nome da skill: `token-economy` |
