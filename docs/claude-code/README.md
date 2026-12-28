# Claude Code no dev-sandbox

Guias sobre como o Claude Code se comporta dentro do container e como tirar
proveito dele. Valem também, em boa parte, fora do Docker.

| Guia | Responde |
|---|---|
| [Um consultor do projeto](./consultor-do-projeto.md) | Por que uma conversa nova pode já começar sabendo o projeto, e quais peças fazem isso (introdução) |
| [Montar o consultor](./montar-consultor.md) | Como montar o consultor em qualquer projeto, passo a passo, com a skill `/montar-consultor` |
| [Espelhar repositórios de fora](./mirrors.md) | Como deixar outros repositórios em `mirrors/` para o Claude ler, fixos numa versão ou sempre atualizados, com a skill `/mirrors` |
| [Instalar e atualizar as skills](./atualizar-skills.md) | Como levar as skills do dev-sandbox para um projeto, receber versões novas (perguntando ou sozinha) e voltar atrás, com a skill `/update-skills` |
| [Base de conhecimento sob demanda](./base-de-conhecimento.md) | Como manter a documentação oficial local e saber quais artigos conferir quando ela muda |
| [Capturar artigos da web](./mirrors-de-artigos.md) | Como guardar um artigo, uma lista ou uma cadeia de artigos em Markdown (Defuddle), sem repetir páginas, e quando atualizá-los |
| [Calibração da `/estudar`](./estudar-calibracao.md) | O que a skill aprendeu escrevendo guias a partir de artigos, a confiabilidade de cada fonte, e como você a calibra |
| [Espelhar sites de documentação](./mirrors-de-sites.md) | Quando e como copiar a documentação de um site sem repositório git (`llms.txt`), quais sites servem e quando preferir o git |
| [Instrução ou mecanismo](./instrucao-ou-mecanismo.md) | O que vai no `CLAUDE.md`/rules e o que vai em settings, hooks ou no Docker; o teste da linha, com o caso da v0.4 |
| [Memória e instruções](./memoria-e-instrucoes.md) | O que é a memória automática, como difere de `CLAUDE.md`/`AGENTS.md`/rules, como fica separada por projeto no container |
| [Limite de uso](./limite-de-uso.md) | Qual limite eu atingi, o que devolve o acesso, o que não adianta, e a armadilha da chave de API esquecida |
| [Sessões e persistência](./sessoes-e-persistencia.md) | O que sobrevive ao `exit`, a pasta `/tmp/claude-*`, como retomar trabalho depois do limite de uso, atualizações |
| [Estado entre sessões](./estado-entre-sessoes.md) | Onde guardar pendências e próximo passo para a próxima sessão: memória de projeto ou arquivo de progresso, e como não ter duas fontes |
| [Trabalhar por projeto](./projetos.md) | O que é um projeto para o Claude, o que é guardado por projeto, projetos com vários repositórios, onde pôr cada instrução, o ciclo da memória, sessões longas |
| [Preservar conversas](./preservar-conversas.md) | O que o Claude apaga e quando, como guardar sessões valiosas (nome, `/export`, PKM) e um hook que arquiva tudo |
| [Migrar memórias](./migrar-memorias.md) | Levar memórias de uma pasta de projeto para outra (saída da v0.1, uso de `--nome`, projeto movido) |
| [Compartilhar memórias](./compartilhar-memorias.md) | Como uma memória vale em todos os projetos, numa lista ou numa categoria (`dev`), sincronizada, sem misturar as específicas, com a skill `/share-memories` |
| [Memórias que se conectam](./memorias-como-sinapses.md) | (Especulativo) Se a memória do Claude Code está virando um grafo tipo Obsidian, ou sinapses; como ver o grafo hoje |
| [Por baixo dos panos](./por-baixo-dos-panos/README.md) | Como o Claude Code funciona por dentro: janela de contexto, o que carrega e quando, reenvio a cada pedido, cache, compactação, subagentes |
| [Modelo e esforço](./modelo-e-esforco.md) | Qual modelo e qual nível de esforço usar, com um diário de campo para comparar com a prática (esboço) |
| [Economia de tokens](./economia-de-tokens.md) | O que a skill `token-economy` faz, quanto economiza de verdade, quando vale instalar e como ajustar ao projeto |
| [Como a `token-economy` foi feita e testada](./economia-de-tokens-o-experimento.md) | De onde veio a skill, os testes (planos, execução, acionamento, lote no Sonnet), os números e o que eles não provam |

Relacionados: [backup e git](../guias/backup-e-git.md) (como não perder
`~/.claude`) e [sessões paralelas](../guias/portas-e-sessoes-paralelas.md)
(vários Claudes ao mesmo tempo).

## Como o Claude Code recebe as instruções do ambiente

A imagem copia [`sandbox/AGENTS.md`](../../sandbox/AGENTS.md) para
`/etc/claude-code/CLAUDE.md`, o local de instruções "managed" do Claude Code
no Linux. Ele carrega sozinho em todo projeto aberto **dentro do
container**, e só lá: o seu `~/.claude/CLAUDE.md` do host não é tocado
([prova de que carrega sozinho](../aprendizados/2026-10-etc-claude-md-carrega-sozinho.md)).

Ver se carregou: rode `/context` numa sessão e procure em *Memory files*.
