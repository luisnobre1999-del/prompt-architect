# Segurança

## Como reportar

Encontrou uma falha de segurança (por exemplo, um padrão do hook que deixa passar uma chave colada, ou uma instrução da skill que induz o agente a uma ação perigosa)? **Não abra uma issue pública.**

Use o relato privado do GitHub: aba **Security** do repositório, **Report a vulnerability** (Security Advisories). Descreva o que você viu, como reproduzir e o impacto.

Se a opção não aparecer, abra uma issue pedindo um contato privado, sem detalhar a falha.

Você receberá uma resposta assim que possível; este é um projeto mantido por uma pessoa, sem prazo garantido.

## O que o projeto cobre

- **Hook `hooks/prompt-lint.py`:** bloqueia mensagens que contêm padrões de chave de API colados por engano. É uma rede de proteção simples, não um detector completo de segredos.
- **Skill:** roda isolada, sem permissão de escrita, e trata conteúdo externo como dado. Os hooks de exemplo em `hooks-de-enforcement.md` são guarda-corpo, não isolamento.
- **Cadeia de suprimentos:** quem instala skills, hooks ou plugins de terceiros (inclusive este) deve ler os arquivos antes. Hooks rodam com os seus privilégios.

## Versões com suporte

Só a versão mais recente na `main` recebe correções.
