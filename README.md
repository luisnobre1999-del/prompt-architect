# prompt-architect

**Português** · [English](README.en.md)

[![Validar](https://github.com/luisnobre1999-del/prompt-architect/actions/workflows/validar.yml/badge.svg)](https://github.com/luisnobre1999-del/prompt-architect/actions/workflows/validar.yml)
[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-green.svg)](LICENSE)
![Claude Code](https://img.shields.io/badge/testada%20no-Claude%20Code-orange)
![Orca](https://img.shields.io/badge/testada%20no-Orca-blue)

![Quadrinho: sem a skill, o robô reescreve 47 arquivos com o projeto pegando fogo; com a skill, muda 1 linha, os testes passam e ele vai tomar um café](docs/capa.svg)

**Você fala igual doido. O agente entende igual gente.**

Skill (padrão aberto `SKILL.md`) que transforma ideias brutas, ditados de voz e rascunhos em prompts e especificações de tarefa **enxutos e verificáveis** para agentes de código. O objetivo é gastar menos tokens, acertar de primeira e evitar risco de segurança. Também monta prompts de coordenador e Task Specs de worker para o [Orca](https://github.com/stablyai/orca) e audita arquivos de instruções (`CLAUDE.md`, `AGENTS.md`, skills, system prompts).

*In English: a skill that turns rough ideas, voice dictation and drafts into lean, verifiable prompts and task specs for coding agents (Claude Code first, with Orca support). Documentation is in Brazilian Portuguese. Yes, the jokes too.*

## Antes e depois (ou: você às 23h47 vs. o prompt de gente grande)

Você, de madrugada, escrevendo do jeito que vier:

```
/prompt-architect #direto renomeia a função getUser pra fetchUser no src/api.ts e roda os testes
```

A skill devolve algo que o agente consegue executar sem pedir demissão, com escopo, limite e critério de pronto:

```
Renomeie a função `getUser` para `fetchUser`, definida em src/api.ts. Atualize também todas as
referências a ela no repositório (imports, chamadas, mocks e testes), para que nada quebre.

Limites: não altere comportamento, assinatura, nem funções ou símbolos de nome parecido
(ex.: `getUserById`). Não mexa em arquivos sem referência a `getUser`.

Descubra o comando de teste em package.json (ou na config do projeto) e rode a suíte completa.
Se houver typecheck ou lint, rode também.

Pronto quando: `grep -rw getUser` não retornar nada fora de histórico, node_modules e dist, e os
testes passarem. Reporte em poucas linhas os arquivos alterados e o resultado dos testes. Se
algum teste já falhava antes da mudança, diga qual e não o corrija.
```

Abaixo do prompt, a skill indica o agente, o modelo e o esforço recomendados. Você responde `executa` na mesma conversa e o agente roda. É isso: a bagunça fica com a skill, o resultado fica com você.

![Animação: o pedido bagunçado é digitado, a skill responde com o prompt pronto e a calibração](docs/demo.gif)

*Animação montada a partir de uma resposta real da skill; não é gravação de tela.*

## Os quatro modos (um para cada tipo de bagunça)

| Modo | Quando | O que entrega |
|---|---|---|
| Agente único | Tarefa localizada, o caso comum | Prompt curto com objetivo, limites, verificação e critério de pronto |
| Coordenador no Orca | Duas ou mais frentes independentes, com arquivos sem sobreposição | Prompt de coordenador no contrato do Orca instalado |
| Task Spec de worker | Uma frente de um trabalho dividido | Especificação autocontida de 6 campos |
| Auditoria de contexto | Você entrega um `CLAUDE.md`, `AGENTS.md` ou system prompt | Versão enxuta, com o que manter, cortar, mover para hook ou para arquivo sob demanda |

Se faltar algo que muda o resultado, a skill pergunta antes (de 1 a 4 perguntas com opções), em vez de chutar e torcer. Escreva `#direto` no pedido para pular as perguntas; as premissas aparecem declaradas na resposta.

## Instalação (menos de dois minutos, sem sofrimento)

Mais simples: abra o Claude Code e peça (sim, o Claude instala a skill que ensina o Claude)

> Instale a skill deste repositório seguindo o README: https://github.com/luisnobre1999-del/prompt-architect

Ou com a CLI aberta `skills` (ela acha a skill neste repositório e instala no projeto; o Claude Code recebe um link simbólico):

```bash
npx skills add luisnobre1999-del/prompt-architect
```

Ou manualmente, em um terminal tipo bash (Mac, Linux, Git Bash no Windows):

```bash
git clone https://github.com/luisnobre1999-del/prompt-architect.git
cd prompt-architect
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/hooks
cp -r skills/prompt-architect ~/.claude/skills/
cp agents/prompt-architect.md ~/.claude/agents/    # opcional: subagente dedicado
cp hooks/prompt-lint.py ~/.claude/hooks/           # opcional: veja "Hook"
```

Depois, no Claude Code: `/reload-skills` e `/skills`.

### Hook (opcional)

`hooks/prompt-lint.py` é o segurança da porta: roda a cada mensagem, sem LLM, bloqueia chaves de API coladas por engano e dá dicas leves em pedidos vagos. Acrescente em `~/.claude/settings.json`, dentro de `hooks.UserPromptSubmit`, sem remover entradas existentes:

```json
{
  "hooks": [
    { "type": "command", "command": "python \"$HOME/.claude/hooks/prompt-lint.py\"", "timeout": 5 }
  ]
}
```

No Windows use o caminho completo com barras normais (`C:/Users/SEU_USUARIO/.claude/hooks/prompt-lint.py`).

### Outros agentes (experimental)

Aponte para a mesma pasta em vez de copiar (symlink ou junction):

- Google Antigravity: `~/.gemini/antigravity/skills/prompt-architect`
- Hermes Agent: `~/.hermes/skills/prompt-architect`
- OpenCode já lê `~/.claude/skills/`; não duplique em `~/.agents/skills/`.

Fora do Claude Code, os campos `context`, `model`, `when_to_use`, `argument-hint`, `background` e `disallowed-tools` do cabeçalho podem ser ignorados: a skill roda na conversa principal, sem isolamento e sem bloqueio de escrita. Para enviar pela API de Skills ou pelo claude.ai, remova esses campos do cabeçalho.

## Uso (digite, aperte Enter, relaxe)

```
/prompt-architect <ideia bruta, rascunho ou ditado>
/prompt-architect @arquivo.txt
/prompt-architect audite este CLAUDE.md: <conteúdo>
```

A skill roda isolada e só enxerga o texto passado no comando: escreva o pedido na mesma mensagem. Comandos curtos e diretos ("rode os testes") não precisam dela.

## O que tem dentro da caixa

```
skills/prompt-architect/
  SKILL.md                      protocolo em 5 etapas e os 4 modos
  references/                   9 módulos, carregados sob demanda (em geral um por uso)
    orca-multi-harness.md         coordenador e Task Spec de worker no Orca
    rag-e-agentic-rag.md          RAG e agente de busca
    harness-engineering.md        ambiente do agente: contexto, regras, compactação
    hooks-de-enforcement.md       três hooks testados para o Claude Code
    agentes-memoria-e-avaliacao.md  delegação, tarefas longas, memória, avaliação
    documentos-e-citacoes.md      documentos longos e respostas com fonte
    tecnicas-de-prompt.md         técnicas, exemplos, formato, entrada ditada
    sistemas-agentes-seguranca.md verificação, saída estruturada, ferramentas, segurança
    modelos-e-custo.md            preços, cache, esforço, higiene de sessão
    ajustes-por-sintoma.md        cláusulas para apps que chamam a API do Claude
agents/prompt-architect.md      subagente dedicado, somente leitura
hooks/prompt-lint.py            hook opcional de mensagem
evals/                          16 casos de teste e o executor
scripts/validar.py              validação estática usada pela CI
```

## Limitações (a parte em que a gente é sincero)

Propaganda boa mostra o que funciona; README bom também mostra o que não:

- **Testada no Claude Code e no Orca.** Em outros agentes o uso é experimental, e os caminhos de instalação acima não foram reverificados.
- **Os testes medem a forma do prompt gerado** (critério de pronto, Orca só quando cabe, tamanho), não se o agente que recebe o prompt acerta a tarefa.
- **Preços e parâmetros de modelo mudam.** A tabela de `modelos-e-custo.md` é datada (23/12/2026); confirme na página do fornecedor.
- **O contrato do Orca muda por versão.** Os prompts de coordenador mandam carregar o guia da versão instalada, que prevalece sobre a referência.
- **Os hooks de exemplo** foram executados com entradas simuladas, não dentro de uma sessão real. Hook é guarda-corpo, não isolamento.

## Contribuir (PRs são bem-vindos, café também)

Veja [CONTRIBUTING.md](CONTRIBUTING.md). Para reportar problema de segurança, veja [SECURITY.md](SECURITY.md). Histórico de versões em [CHANGELOG.md](CHANGELOG.md).

## Licença

[MIT](LICENSE): use, mexa, quebre, conserte. Só mantenha o aviso de licença.

---

Se a skill te poupou uma tarde, dá uma estrela no repositório. Se ela te custou uma tarde, abre uma issue.
