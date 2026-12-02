# prompt-architect

Skill para Claude Code (padrão aberto `SKILL.md`) que transforma ideias brutas, ditados de voz e rascunhos em prompts estruturados, precisos e econômicos em tokens. Também gera prompts de coordenação e Task Specs autocontidas para workers no [Orca](https://github.com/stablyai/orca).

## O que vem no pacote

| Caminho | Função |
|---|---|
| `skills/prompt-architect/` | Skill (`SKILL.md` + 4 módulos em `references/` carregados sob demanda) |
| `agents/prompt-architect.md` | Subagente dedicado, somente leitura, com memória de usuário |
| `hooks/prompt-lint.py` | Hook opcional `UserPromptSubmit`, sem LLM: bloqueia chaves de API coladas e dá dicas leves em pedidos vagos |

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

### Outros harnesses

Aponte para a mesma pasta em vez de copiar (symlink ou junction):

- Google Antigravity: `~/.gemini/antigravity/skills/prompt-architect`
- Hermes Agent: `~/.hermes/skills/prompt-architect`
- OpenCode já lê `~/.claude/skills/`; não duplique em `~/.agents/skills/`.

## Uso

```
/prompt-architect <ideia bruta, rascunho ou ditado>
```

Comandos curtos e diretos ("rode os testes") não precisam da skill.

## Licença

MIT
