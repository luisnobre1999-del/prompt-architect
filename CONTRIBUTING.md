# Como contribuir

Obrigado pelo interesse. Contribuições pequenas e focadas são as mais fáceis de revisar.

## Antes de abrir um PR

1. Abra uma issue ou comente em uma existente se a mudança for grande.
2. Crie uma branch a partir da `main`.
3. Rode a validação, que não usa LLM e não custa nada:

   ```bash
   python scripts/validar.py
   ```

   Ela confere o cabeçalho do `SKILL.md`, se toda referência citada existe, se os casos de teste são válidos, se os scripts compilam e se há chave de API em arquivo rastreado. A mesma validação roda na CI.

## Mudou o comportamento da skill?

Rode os casos de teste antes e depois, contra a versão do repositório (sem tocar na sua cópia instalada):

```bash
python evals/rodar.py minha-rodada --skill skills/prompt-architect --comando prompt-architect-teste
```

**Os testes chamam o CLI `claude` e consomem a cota da sua conta** (12 casos × 3 execuções por padrão). Use `--execucoes 1` ou `--so 03-simples,09-orca-m3` para uma rodada barata. As saídas ficam em `evals/saidas/`, que não vai para o Git.

Os testes são de fumaça: conferem a forma do prompt gerado, não se o agente que o recebe acerta a tarefa. Descreva no PR o que você leu nas respostas, não só o placar.

## Regras do projeto

- Cada frase da skill precisa mudar o comportamento do agente; corte o que ele já faria sozinho.
- Referências são regras de decisão e cláusulas prontas, não tutoriais. Datas e números só com fonte e data.
- Fora do Orca, a resposta não menciona Orca.
- Nada de segredo, caminho pessoal, nome de cliente ou material de terceiros copiado.
- Commits pequenos, em português e no imperativo ("Adiciona ...", "Corrige ...").

Ao contribuir você concorda em licenciar sua contribuição sob a [licença MIT](LICENSE) do projeto.
