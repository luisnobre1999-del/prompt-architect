# Orca: coordenador (M2) e Task Spec de worker (M3)

> Conferido contra o guia `orchestration` do Orca 1.4.312 em 19/12/2026. O contrato do Orca muda por versão: todo prompt de coordenador manda carregar o guia da versão instalada, e esse guia prevalece sobre este arquivo.

## Conteúdo

1. Quando usar M2 em vez de M1
2. Regras do contrato do Orca
3. Modelo de prompt de coordenador (M2)
4. Modelo de Task Spec de worker (M3)
5. Escolha de agente e de modelo
6. Instalação desta skill em outros agentes

## 1. Quando usar M2 em vez de M1

Vários workers multiplicam o custo: cada um recarrega instruções, ferramentas e contexto, e reexplora o projeto. Use M2 só quando todas as condições valem:

- **Frentes independentes:** uma frente não precisa do resultado da outra.
- **Dono de arquivo:** dois workers nunca editam o mesmo arquivo.
- **Ganho real:** o paralelismo, o isolamento de contexto ou a revisão com contexto limpo compensam o custo.

Trabalho acoplado, tarefa pequena ou sem divisão clara de arquivos: fique em M1. Na dúvida, M1.

## 2. Regras do contrato do Orca

- **Executável:** resolva uma vez por sessão e reutilize. Use `$ORCA_CLI_COMMAND` se existir; senão `orca-dev` quando houver `ORCA_DEV_REPO_ROOT`; senão `orca-ide` no Linux fora de um terminal do Orca (ali `orca` puro costuma ser o leitor de tela do GNOME); senão `orca`. Abaixo, `ORCA` representa esse executável.
- **Guia da versão:** antes de orquestrar, rode `ORCA skills get orchestration` (sem `--json`) e siga o que ele disser. Não invente opção de comando.
- **Início de worker:** `ORCA orchestration worker-start --environment local --spec "<tarefa>" --worktree current --agent <agente>`. Texto com várias linhas vai em arquivo (`--spec-file`, `--body-file`); não use heredoc.
- **Worktree:** `--worktree current` é o padrão. Crie worktree novo (`--worktree new-child --name <nome>`) só quando o usuário pedir ou quando as edições paralelas conflitariam. Não faça checkout manual; o `worker-start` cria o espaço do worker.
- **Lotes:** inicie as frentes independentes juntas, em um único comando de shell, até cerca de 4 por vez; as demais, conforme as primeiras voltarem.
- **Fim de turno, sem polling:** depois de iniciar os workers, encerre o turno. O Orca acorda o coordenador quando um worker termina. Não faça polling nem script de espera: isso consome a correspondência e o Orca fica sem ter com o que acordar o coordenador.
- **Falar com worker:** `ORCA orchestration send --to dispatch:<id> --subject "<assunto>" --body "<mensagem>"`; acrescente `--interrupt` para interromper o turno atual. Para ler a saída recente: `ORCA orchestration worker-read --dispatch <id>`. Não leia nem conduza pelo terminal do worker.
- **Manter aberto:** use `--keep-open` só quando o usuário vai continuar usando o chat do worker. Um worker fechado é reaberto pelo `send`.
- **Sem retorno esperado:** se nada precisa voltar ao coordenador, não inicie worker; crie o espaço com `ORCA worktree create --name <nome> --no-parent --agent <agente> --prompt "<resumo>" --json` e encerre o turno.
- **Falha:** se `send`, `reply` ou `worker-start` falhar, faça só o que a CLI imprimir. Não repita por conta própria.
- **Modelo:** passe `--model` só se o usuário nomeou um.
- **Resultado:** resuma a evidência que o worker reportou; rode a checagem de novo só diante de lacuna ou contradição. Um teste que falha no relatório é um resultado a relatar, não uma tarefa falha.

## 3. Modelo de prompt de coordenador (M2)

Adapte os trechos entre colchetes; mantenha o resto.

```
<task>
[Objetivo geral e motivo, em uma ou duas frases.]
</task>

<orchestration>
Você é o coordenador no Orca. Resolva o executável do Orca uma vez (ORCA_CLI_COMMAND, senão orca) e rode `ORCA skills get orchestration`; siga esse guia em tudo.
Inicie um worker por frente, todos no mesmo comando de shell, e encerre o turno. O Orca acorda você quando terminarem. Não faça polling.

Frentes (arquivos sem sobreposição):
1. [nome]: [objetivo]. Pode editar: [arquivos ou pastas]. Evidência: [comando ou artefato].
2. [nome]: ...
</orchestration>

<constraints>
[Limites comuns: o que nenhum worker pode tocar; sem push, sem deploy, sem apagar dados.]
Teto: [número] workers. Se uma frente depender de outra, execute-as em sequência.
</constraints>

<verification>
Ao ser acordado, leia o relatório de cada worker, confira que nenhum editou arquivo fora do permitido e consolide: [formato do relatório final].
Pronto quando: [critério verificável do conjunto].
</verification>
```

## 4. Modelo de Task Spec de worker (M3)

O worker não vê a conversa: a especificação precisa bastar sozinha. Use sempre estes seis campos, com estes nomes.

```
Alvo: [arquivo, módulo ou componente, com caminho real]
Mudança Exata: [o que muda, em termos observáveis]
Restrições: [o que não fazer; comportamento a preservar; sem push e sem deploy]
Arquivos Permitidos para Edição: [lista fechada; o resto é só leitura]
Entregável: [o que o worker devolve: diff, relatório, arquivo]
Evidência Verificável de Conclusão: [comando e resultado esperado]
```

Se o usuário disse em qual máquina rodar, a especificação termina com a linha `Placement: <máquina> (<tipo> <id>), <motivo>.`

## 5. Escolha de agente e de modelo

- **Agente:** use o que o usuário nomeou; senão, o mesmo agente do coordenador. Não assuma que outra CLI está instalada.
- **Papéis:** síntese, plano de risco e resolução de conflito ficam com o coordenador; implementação delimitada vai para workers em modelo menor.
- **Esforço:** médio por padrão. Suba só para planejamento difícil ou depois de uma falha.
- **Agentes diferentes** (Claude Code, Codex, OpenCode, Antigravity, Hermes) só quando a diversidade de modelo ou a cota separada compensarem o custo de coordenação.
- **Dados:** não envie segredo, credencial ou dado de cliente a agente de terceiros ou de plano gratuito; alguns treinam com o que recebem.

Exemplo de política de um usuário (adapte; não é regra da skill): um agente com cota própria como worker de código padrão; o agente gratuito só para material genérico em uma pasta isolada; o agente cobrado por uso com moderação; migração de banco, segurança e orquestração sempre no modelo principal.

## 6. Instalação desta skill em outros agentes

Mantenha uma única cópia real em `~/.claude/skills/prompt-architect/` e aponte os demais para ela, sem duplicar. Caminhos informados pelas documentações de cada agente e não reverificados nesta revisão; confirme na versão que você usa.

| Agente | Como conectar | Observação |
|---|---|---|
| Claude Code | pasta real | suporta todos os campos do cabeçalho |
| OpenCode | lê `~/.claude/skills/` | não duplique em `~/.agents/skills/` |
| Google Antigravity | link em `~/.gemini/antigravity/skills/prompt-architect` | sem bloqueio de acionamento automático |
| Hermes Agent | link em `~/.hermes/skills/prompt-architect` | espera `SKILL.md` no topo da pasta |
| Codex CLI | link em `~/.codex/skills/` | analisador de YAML mais estrito |

Fora do Claude Code, os campos `context`, `model`, `when_to_use`, `argument-hint`, `background` e `disallowed-tools` podem ser ignorados: a skill roda na conversa principal, sem isolamento e sem bloqueio de escrita.
