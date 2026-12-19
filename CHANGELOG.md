# Histórico de mudanças

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). Este projeto usa [versionamento semântico](https://semver.org/lang/pt-BR/).

## [1.0.0] - pendente de data

Primeira versão estável, reunindo as mudanças abaixo.

### Adicionado
- Modo de auditoria de contexto: recebe `CLAUDE.md`, `AGENTS.md` ou system prompt e devolve a versão enxuta.
- Checagem final antes da entrega (critério de pronto, escopo, segredos, tamanho).
- Referências novas: `rag-e-agentic-rag`, `harness-engineering`, `hooks-de-enforcement` (três hooks testados), `agentes-memoria-e-avaliacao`, `documentos-e-citacoes` e `tecnicas-de-prompt`.
- Pasta `evals/` com 12 casos e um executor que testa a versão do repositório em pasta temporária.
- `scripts/validar.py` e workflow de CI sem LLM e sem custo.
- `.gitignore`, `CHANGELOG`, `CONTRIBUTING`, `SECURITY` e modelos de issue e de pull request.
- Campo `compatibility` no cabeçalho da skill.

### Alterado
- O alvo passou a ser agentes de código em geral; o Orca virou especialidade em referência própria e só aparece na resposta quando é o destino.
- `SKILL.md` enxuto (de 1.368 para cerca de 1.190 palavras), com descrição em terceira pessoa e com acentos.
- Referência do Orca refeita contra o guia de orquestração da versão 1.4.312, com modelo de prompt de coordenador e Task Spec de 6 campos.
- `sistemas-agentes-seguranca` ganhou cadeia de suprimentos (skills, hooks e plugins de terceiros) e as superfícies de injeção esquecidas (memória, subagente, resumo de compactação).
- `modelos-e-custo` com preços conferidos nas páginas dos fornecedores em 19/12/2026, e metade do tamanho.
- Subagente: memória só com o que o usuário afirmou no pedido, com data por item e teto de 20 itens.
- Hook `prompt-lint.py`: palavras-chave casam por palavra inteira e listas contam como estrutura.

### Removido
- `tecnicas-e-grounding.md`, dividido em `tecnicas-de-prompt` e `documentos-e-citacoes`.
- Título fixo "(Orca & Modelos)" na seção de calibração da resposta.

## [0.2.0] - 2026-12-03

### Alterado
- Entrada vazia ou caminho de arquivo tratados explicitamente.
- A resposta termina com a instrução "executa".
- Terminal liberado para a skill.

## [0.1.0] - 2026-12-01

### Adicionado
- Primeira versão da skill `prompt-architect`, com subagente, hook e quatro módulos de referência.

[1.0.0]: https://github.com/luisnobre1999-del/prompt-architect/compare/f8013c0...main
[0.2.0]: https://github.com/luisnobre1999-del/prompt-architect/compare/519fef6...f8013c0
[0.1.0]: https://github.com/luisnobre1999-del/prompt-architect/commit/519fef6
