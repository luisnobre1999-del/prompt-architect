# prompt-architect

Skill (padrão aberto `SKILL.md`) que transforma ideias brutas, ditados de voz e rascunhos em prompts e especificações de tarefa enxutos e verificáveis para agentes de código. O objetivo é gastar menos tokens, acertar de primeira e evitar risco de segurança. Também gera prompts de coordenador e Task Specs de worker para o [Orca](https://github.com/stablyai/orca) e audita arquivos de instruções (`CLAUDE.md`, `AGENTS.md`, skills, system prompts).

**Onde foi testada:** Claude Code e Orca. Em outros agentes o uso é experimental.

## O que vem no pacote

| Caminho | Função |
|---|---|
| `skills/prompt-architect/SKILL.md` | Protocolo em 5 etapas e 4 modos (agente único, coordenador no Orca, Task Spec de worker, auditoria de contexto) |
| `skills/prompt-architect/references/` | 9 módulos carregados sob demanda: Orca, RAG e busca por agente, harness, hooks de garantia, agentes e memória, documentos e citações, técnicas de prompt, verificação e segurança, modelos e custo |
| `agents/prompt-architect.md` | Subagente dedicado, somente leitura, com memória de usuário |
| `hooks/prompt-lint.py` | Hook opcional `UserPromptSubmit`, sem LLM: bloqueia chaves de API coladas e dá dicas leves em pedidos vagos |
| `evals/` | 12 casos de teste e o executor (`rodar.py`) |

## Instalação

```bash
git clone https://github.com/luisnobre1999-del/prompt-architect.git
cd prompt-architect
mkdir -p ~/.claude/skills ~/.claude/agents ~/.claude/hooks
cp -r skills/prompt-architect ~/.claude/skills/
cp agents/prompt-architect.md ~/.claude/agents/
cp hooks/prompt-lint.py ~/.claude/hooks/
```

Depois, no Claude Code: `/reload-skills` e `/skills`.

### Hook (opcional)

Acrescente em `~/.claude/settings.json`, dentro de `hooks.UserPromptSubmit`, sem remover entradas existentes:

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

## Uso

```
/prompt-architect <ideia bruta, rascunho ou ditado>
/prompt-architect @arquivo.txt
/prompt-architect audite este CLAUDE.md: <conteúdo>
```

Escreva `#direto` no pedido para pular as perguntas. Comandos curtos e diretos ("rode os testes") não precisam da skill.

## Testes

```bash
python evals/rodar.py minha-rodada --skill skills/prompt-architect --comando prompt-architect-teste
```

Roda os casos de `evals/casos.json` contra a versão do repositório, em pasta temporária, sem tocar na cópia instalada. Requer o CLI `claude` e consome cota. É teste de fumaça da forma do prompt (presença de critério de pronto, ausência de menção ao Orca fora do Orca, tamanho), não medição de resultado.

## Licença

MIT
