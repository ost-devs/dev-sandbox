# Documentação do dev-sandbox

Comece pelo [README](../README.md) para instalar. O *porquê* de cada linha do
script e do `Dockerfile` está em [`DOCUMENTACAO.md`](../DOCUMENTACAO.md).

## Guias

| Guia | Para quando você quer... |
|---|---|
| [Segurança](./guias/seguranca.md) | Saber o que o container protege, o que não protege e onde estão as brechas |
| [Backup e git](./guias/backup-e-git.md) | Desfazer besteira do agente e guardar as configs dos agentes sem vazar tokens |
| [Portas e sessões paralelas](./guias/portas-e-sessoes-paralelas.md) | Ver o app no navegador, lidar com Tauri, rodar vários containers ou agentes, usar outra conta do Claude ao mesmo tempo |
| [Filosofia da imagem](./guias/filosofia-da-imagem.md) | Entender o tamanho da imagem, adicionar linguagens, descobrir o que enche o disco e limitar o cache do Docker |
| [Atualização](./guias/atualizacao.md) | Atualizar agentes, imagem e host, e voltar atrás se algo quebrar |
| [Branches](./guias/branches.md) | Trabalhar com agentes numa branch `claude` só e saber quando abrir outra |
| [Usar na nuvem](./guias/nuvem.md) | Ter o mesmo ambiente sem Docker, numa VM da Anthropic, abrindo pelo navegador ou pelo celular (claude.ai/code) |

## Claude Code

| Guia | Para quando você quer... |
|---|---|
| [Memória e instruções](./claude-code/memoria-e-instrucoes.md) | Entender memória automática, `CLAUDE.md`, `AGENTS.md` e rules |
| [Sessões e persistência](./claude-code/sessoes-e-persistencia.md) | Saber o que sobrevive ao `exit` e retomar trabalho depois |
| [Trabalhar por projeto](./claude-code/projetos.md) | Organizar projetos, instruções e memória ao longo do tempo |
| [Preservar conversas](./claude-code/preservar-conversas.md) | Não perder sessões valiosas para a faxina de 30 dias |
| [Migrar memórias](./claude-code/migrar-memorias.md) | Levar memórias de um caminho de projeto para outro |
| [Por baixo dos panos](./claude-code/por-baixo-dos-panos/README.md) | Entender contexto, cache, compactação e subagentes, e por que conversas longas custam mais |
| [Instrução ou mecanismo](./claude-code/instrucao-ou-mecanismo.md) | Decidir se uma regra vira linha no `CLAUDE.md` ou trava na configuração |
| [Modelo e esforço](./claude-code/modelo-e-esforco.md) | Escolher modelo e esforço sem usar bazuca para matar mosca |
| [Economia de tokens](./claude-code/economia-de-tokens.md) | Chegar ao mesmo resultado gastando menos tokens, com a skill `token-economy` |
| [Um consultor do projeto](./claude-code/consultor-do-projeto.md) | Entender por que não depender de uma conversa longa para o Claude conhecer o projeto |
| [Montar o consultor](./claude-code/montar-consultor.md) | Montar esse consultor no seu projeto com a skill `/montar-consultor` |

## Ferramentas para qualquer projeto

[`utils/`](../utils/README.md): skills do Claude Code que não dependem do
dev-sandbox, como `/montar-consultor` e `/mirrors`.

## Aprendizados

[`aprendizados/`](./aprendizados/README.md): problemas reais, causas e
soluções. Contribuições são bem-vindas.

## Inglês para devs

| Material | Para quando você quer... |
|---|---|
| [Glossário](./ingles-para-devs/glossario.md) | Entender os nomes e comandos em inglês das skills (`share-memories` e as próximas) |
