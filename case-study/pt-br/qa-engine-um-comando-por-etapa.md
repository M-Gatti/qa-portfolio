# qa-engine: um comando por etapa de QA, para a IA escrever e o script executar

> ✅ **Aplicado na prática** · projeto próprio, público, rodando todo dia em CI · dezembro de 2026
> Código: [github.com/M-Gatti/qa-engine](https://github.com/M-Gatti/qa-engine) · Relatório diário: [m-gatti.github.io/qa-engine](https://m-gatti.github.io/qa-engine/)
> Demonstrado em dois sites públicos de prática (TodoMVC e OWASP Juice Shop) e num portal fictício usado nos testes do próprio motor. Sem dado, nome ou tela de cliente.
> Construído com apoio de IA: as specs, as decisões e a revisão são minhas; boa parte do código foi escrita pela IA a partir delas.

## O problema

Num projeto real de QA com assistente de IA, a maior parte do orçamento mensal da ferramenta foi gasta montando estrutura, e não testando. Olhando para onde o orçamento foi, três hábitos apareceram:

1. **O agente fazia trabalho mecânico passo a passo**: rodar testes, copiar vídeos, montar PDF, anexar no work item. Cada passo reenviava a conversa inteira.
2. **Logs longos eram colados no chat**, e toda mensagem seguinte carregava esses logs.
3. **Regra era só pedido.** "Nunca anexe sem aprovação" escrito no prompt é desejo; nada garantia isso.

A pergunta passou a ser: qual é o menor pedaço de trabalho de IA num ciclo de QA, e o que um script simples faz no lugar?

## A decisão

**O script executa, a IA escreve, o QA aprova.**

| Etapa | Quem faz |
|---|---|
| Ler a história, levantar dúvidas, escrever casos | IA, um chat curto por etapa |
| Escrever os testes Playwright (partindo de um fluxo gravado) | IA |
| Login por perfil, execução, evidência (vídeo por perfil + PDF) | `qa rodar <história>` |
| Plano do que vai ser anexado na Task de QA, com hash | `qa plano <história> --task <id>` |
| Aprovar | o QA, lendo o plano |
| Anexar e ler o work item de volta para conferir | `qa aplicar <história> --hash <h>` |

Cada comando imprime no máximo umas 15 linhas e sai com `0` (ok), `1` (teste ou etapa falhou) ou `2` (uma trava parou), para que agente, botão ou pipeline decidam sem ler log.

```mermaid
flowchart LR
  A[História] --> B[IA: casos e testes]
  B --> C[qa rodar]
  C --> D{passou?}
  D -- não --> E[tipo da falha + histórico] --> B
  D -- sim --> F[qa plano: hash]
  F --> G[QA aprova]
  G --> H[qa aplicar: anexa + confere]
```

## Quem decide o quê

| Etapa | Script (sem IA) | IA | Eu (QA) |
|---|---|---|---|
| Ler a história e levantar dúvidas | | propõe dúvidas e riscos | decido o que levar ao PO |
| Casos de teste | `qa revisao` compara rascunho e aprovado | escreve o rascunho | aprovo, ajusto, descarto ou acrescento |
| Testes automatizados | | escreve o código | reviso e decido o que vira teste automatizado |
| Execução e evidências | roda, grava vídeo e PDF | | confiro o resultado |
| Anexar e registrar | plano com hash, grava e lê de volta | | aprovo o plano antes de gravar |

Desde 09/12/2026, o rascunho de casos da IA fica guardado e não pode ser editado; o `qa revisao` mostra o que eu mantive, ajustei, descartei ou acrescentei, e o painel exibe isso em cada suíte. As duas suítes da rotina diária são anteriores ao registro e aparecem como "rascunho da IA não registrado". A ideia veio de um comentário de um Senior QA no post de lançamento do portfólio.

## Travas no código, não no prompt

| Trava | Por quê |
|---|---|
| Só GET, POST e PATCH; só o host, o projeto e o work item do plano | o agente não apaga nem passeia |
| Token só por variável de ambiente, nunca em log | segredo fora do chat |
| Só anexa em work item do tipo e com o prefixo de título configurados | a evidência cai no lugar certo |
| `aplicar` refaz o plano a partir do disco e recusa se hash, arquivo ou work item mudaram | a aprovação vale exatamente para o que foi aprovado |
| `test /rev` na atualização | alguém mexeu no item: nada é gravado |
| Leitura de volta de nome e tamanho dos anexos | "pronto" é estado, não relato |
| Execução com falha marca a evidência `_REPROVADO` | execução reprovada não passa por evidência de aprovação |

## Separar instável de quebrado

Retentativa deixa a suíte verde e esconde instabilidade. Cada execução grava uma linha por teste num histórico, e a ferramenta mostra:

- **tipo da falha**, pela mensagem de erro: elemento não encontrado, asserção, tempo esgotado, sessão/login, rede, massa de dados;
- **instáveis**: passaram e falharam nas últimas 5 execuções, ou passaram só na repetição;
- **falham sempre**: falharam nas últimas 3 execuções seguidas.

O primeiro uso real provou o ponto: duas falhas da suíte pública eram minhas (caminho base errado e um seletor ambíguo), e as duas já voltaram classificadas como *tempo esgotado* e *elemento não encontrado*.

## Evidência guardada só pelo tempo necessário

Evidência mora no work item, não no notebook. O `qa limpar` lê o work item, lista os arquivos locais cujo nome e tamanho batem com um anexo e só apaga com hash aprovado. A última execução fica. Regras, testes, sessões e segredos nunca são tocados. É minimização de dados (LGPD) virando comando, não página de política.

## Rodando sozinho todo dia

Um workflow agendado no GitHub Actions roda duas suítes com os mesmos comandos `qa`, o [TodoMVC](https://demo.playwright.dev/todomvc) público e a loja OWASP Juice Shop (licença MIT, numa cópia em Docker dentro da própria Action, com massa criada pelo teste), e publica um painel com aprovação em 30 dias, testes por dia, falhas por tipo, instáveis, vídeos, PDFs e os relatórios do Playwright.

## O que eu mostraria numa entrevista

- **Spec antes de código**: cada versão começou por uma spec com critérios de aceite, conferidos um a um.
- **Ferramenta testada**: 34 testes sem navegador e um de ponta a ponta contra o portal fictício e um Azure DevOps falso.
- **Limites ditos**: o mobile ainda é gravado à mão; a geração automática de massa para casos que dependem de data é a próxima spec.

## Ferramentas

CLI em Python · Playwright Test · API REST do Azure DevOps · GitHub Actions e Pages · ffmpeg para um vídeo por perfil · fpdf2 para o PDF de resumo
