#!/usr/bin/env python3
"""
Hook determinístico zero-LLM para UserPromptSubmit no Claude Code (CLI e Orca).
Latência típica: <20 ms | Custo: US$ 0.
1. Bloqueia (exit 2) possível vazamento acidental de chaves de API comuns.
2. Emite dica leve via hookSpecificOutput.additionalContext apenas em
   ditados longos sem estrutura ou pedidos vagos de alto impacto.
"""
import json
import re
import sys

SECRET_PATTERNS = [
    r"sk-ant-api03-[A-Za-z0-9\-_]{20,}",
    r"sk-proj-[A-Za-z0-9\-_]{20,}",
    r"AKIA[0-9A-Z]{16}",
    r"ghp_[A-Za-z0-9]{36}",
]

HIGH_IMPACT_KEYWORDS = (
    "refatore", "refactor", "migre", "migrate", "reescreva", "rewrite",
    "arquitetura", "architecture", "autenticação", "auth", "authentication",
    "authorization", "banco de dados", "database", "deploy", "produção", "production"
)
# Palavra inteira: "auth" não casa com "author", nem "produção" com "reprodução".
HIGH_IMPACT_RE = re.compile(
    r"(?<!\w)(?:" + "|".join(re.escape(k) for k in HIGH_IMPACT_KEYWORDS) + r")(?!\w)"
)


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    prompt = (payload.get("prompt") or "").strip()
    if not prompt or prompt.startswith("/"):
        sys.exit(0)

    # 1. Bloqueio determinístico de credenciais acidentais
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, prompt):
            sys.stderr.write(
                "BLOQUEADO pelo prompt-lint: possível chave/credencial detectada no prompt. "
                "Remova o segredo e use variáveis de ambiente antes de reenviar.\n"
            )
            sys.exit(2)

    words = prompt.split()
    word_count = len(words)
    has_structure = bool(re.search(r"(<[a-zA-Z_]+>|```|^#|^\s*(?:[-*]|\d+[.)])\s)", prompt, re.M))
    has_file_ref = "@" in prompt or bool(
        re.search(r"\b[\w\-/]+\.(py|ts|tsx|js|go|rs|sql|md|json)\b", prompt)
    )
    lower_prompt = prompt.lower()

    advisory = None

    # 2. Detecção de ditado/brainstorm longo sem estrutura
    if word_count >= 140 and not has_structure:
        advisory = (
            "[Dica de Engenharia de Contexto] O prompt parece um texto extenso não estruturado "
            f"({word_count} palavras). Se houver ambiguidade crítica de escopo ou requisitos, faça até "
            "3 perguntas objetivas antes de editar arquivos, ou sugira o comando `/prompt-architect`."
        )
    # 3. Detecção de pedido muito curto para mudança de alto impacto sem arquivo especificado
    elif word_count <= 18 and not has_file_ref and HIGH_IMPACT_RE.search(lower_prompt):
        advisory = (
            "[Dica de Engenharia de Contexto] O pedido sugere mudança ampla sem arquivos nem "
            "critérios de aceite explícitos. Investigue os arquivos relevantes primeiro e confirme "
            "escopo e plano antes de aplicar alterações extensas."
        )

    if advisory:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "UserPromptSubmit",
                "additionalContext": advisory
            }
        }))

    sys.exit(0)


if __name__ == "__main__":
    main()
