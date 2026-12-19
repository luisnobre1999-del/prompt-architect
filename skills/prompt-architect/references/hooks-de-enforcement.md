# Hooks de garantia: três modelos testados (Claude Code)

> Formato conferido na documentação oficial de hooks do Claude Code em 19/12/2026. Os três scripts foram executados com entradas simuladas (bloqueio, liberação e caso de borda), não dentro de uma sessão real: teste no seu projeto antes de confiar. Outros agentes têm formatos próprios.

Use quando uma regra não pode falhar e o texto do prompt não basta. Entregue o script, a entrada de configuração e o aviso de limites; nunca instale por conta própria.

## Como um hook decide

- O hook recebe um JSON pela entrada padrão e responde pelo código de saída.
- **Saída 0:** segue normalmente. No evento `UserPromptSubmit`, o texto impresso vira contexto para o modelo.
- **Saída 2:** bloqueia. O texto do erro padrão é entregue ao modelo como motivo.
- **Outra saída:** erro que não bloqueia. Um hook que falha ao iniciar ou estoura o tempo também não bloqueia, a menos que a entrada tenha `"onFailure": "block"`.

## 1. Bloquear comando destrutivo (PreToolUse)

```python
import json, re, sys

PROIBIDOS = [
    r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r",
    r"\bgit\s+push\b.*(--force|-f\b)",
    r"\bgit\s+reset\s+--hard\b",
    r"\bdrop\s+(table|database)\b",
]

dados = json.load(sys.stdin)
comando = dados.get("tool_input", {}).get("command", "")
for padrao in PROIBIDOS:
    if re.search(padrao, comando, re.I):
        print(f"Bloqueado pelo hook: '{comando[:80]}' exige confirmação do usuário. "
              "Pare e relate; não contorne.", file=sys.stderr)
        sys.exit(2)
```

```json
{"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [
  {"type": "command", "command": "python \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/bloqueia.py", "onFailure": "block"}
]}]}}
```

## 2. Não terminar com teste falhando (Stop)

```python
import json, subprocess, sys

COMANDO = "npm test --silent"  # troque pelo comando real do projeto

dados = json.load(sys.stdin)
if dados.get("stop_hook_active"):
    sys.exit(0)  # já bloqueou uma vez neste turno: não prender o agente em laço
r = subprocess.run(COMANDO, shell=True, capture_output=True, text=True)
if r.returncode != 0:
    saida = (r.stdout + r.stderr)[-1500:]
    print(f"Ainda não terminou: `{COMANDO}` falhou. Corrija a causa, sem alterar os testes.\n{saida}",
          file=sys.stderr)
    sys.exit(2)
```

```json
{"hooks": {"Stop": [{"hooks": [
  {"type": "command", "command": "python \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/portao.py", "timeout": 300}
]}]}}
```

O campo `stop_hook_active` evita laço infinito: o hook bloqueia uma vez e, na tentativa seguinte, deixa parar. Use um comando de teste rápido; a suíte lenta trava todo fim de turno.

## 3. Reinjetar regras em sessão longa (UserPromptSubmit)

```python
import json, os, sys

LIMITE_BYTES = 400_000  # calibre: a partir de que tamanho a sessão começa a esquecer
REGRAS = """Regras deste projeto (lembrete):
- Rode os testes antes de dizer que terminou.
- Não faça push nem deploy sem confirmação."""

dados = json.load(sys.stdin)
caminho = dados.get("transcript_path", "")
if caminho and os.path.exists(caminho) and os.path.getsize(caminho) > LIMITE_BYTES:
    print(REGRAS)
```

```json
{"hooks": {"UserPromptSubmit": [{"hooks": [
  {"type": "command", "command": "python \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/reinjeta.py", "timeout": 5}
]}]}}
```

Mantenha o bloco curto e sempre idêntico: texto que muda a cada mensagem custa tokens e quebra o cache. O tamanho do arquivo da conversa é uma aproximação, e ele é gravado com atraso.

## Limites a declarar sempre

- **Guarda-corpo, não isolamento.** A lista de padrões pega o caso comum. O agente pode gravar um script e executá-lo, usar outra ferramenta ou escrever o comando de outra forma. Para garantia real: regras de permissão do agente, sandbox e credenciais fora do alcance.
- **Hook roda com os privilégios do usuário.** Leia qualquer hook de terceiros por inteiro antes de instalar.
- **Onde instalar:** `.claude/settings.json` do projeto (vale para a equipe) ou `~/.claude/settings.json` (vale para o usuário), sem remover entradas existentes.
- **No Windows,** use o caminho completo do script com barras normais.
