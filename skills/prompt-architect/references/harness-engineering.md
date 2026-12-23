# Harness: o ambiente em volta do modelo

> Revisado em 23/12/2026. Os números são direção, não constante. Formatos de hook e opções de ferramenta mudam por versão: confirme na documentação do agente em uso antes de entregar um trecho de configuração.

## Conteúdo

1. O que é e quando importa
2. Diagnóstico: prompt ou harness?
3. Contexto inicial
4. Regras: texto ou mecanismo
5. Ferramentas
6. Sessões longas e compactação
7. Reavaliar a cada modelo
8. Cláusulas prontas
9. Antipadrões

## 1. O que é e quando importa

Harness é tudo o que não é o modelo: instruções do repositório, ferramentas, permissões, hooks, subagentes, memória, compactação e verificação. O mesmo modelo muda de custo, e às vezes de resultado, conforme o harness. Tarefa curta e isolada não precisa de nada disso; um bom prompt basta.

## 2. Diagnóstico: prompt ou harness?

Quando o usuário relata que o agente "ignora a regra", "esquece no meio" ou "gasta demais", a correção raramente é reescrever a frase com mais ênfase. Identifique a camada:

| Sintoma | Camada | Correção |
|---|---|---|
| Regra crítica violada sob pressão (push, apagar, pular teste) | Controle | Hook ou permissão que bloqueia; não texto |
| Regra seguida no início e abandonada depois | Contexto | Reinjeção da regra quando a sessão fica longa; sessão mais curta |
| Agente para antes de terminar | Verificação | Portão de fim de turno que roda o teste |
| Custo alto desde a primeira mensagem | Contexto inicial | Cortar instruções, ferramentas e servidores carregados |
| Agente sem jogada possível, ou culpa o usuário por uma restrição | Instruções em conflito | Conferir o que o harness injeta e remover a contradição |
| Erros na chamada de uma ferramenta própria | Esquema | Esquema plano e validação estrita |

## 3. Contexto inicial

- **Pequeno e estável.** Instruções, definições de ferramentas e servidores conectados são pagos em toda requisição, antes de o usuário digitar. Conteúdo que muda (data, estado) no início quebra o cache.
- **Arquivo de instruções do repositório curto e acionável:** comandos exatos de build, teste e lint; ferramentas e convenções fora do padrão; regras verificáveis; ponteiros para documentos lidos sob demanda. Visão geral do repositório e texto gerado automaticamente aumentam o custo sem melhorar o acerto.
- **Cada linha rastreável a uma falha real.** Ao adicionar uma regra, considere qual sai.
- **No Claude Code:** manter o CLAUDE.md abaixo de 200 linhas; regra de uma parte do código em `.claude/rules/` com `paths`; `/doctor prompt-audit` aponta instrução escrita para modelo antigo, arquivo que não existe e contradição.
- **Medir:** use o comando de inspeção de contexto do agente para ver quanto pesam instruções, ferramentas e memória.

## 4. Regras: texto ou mecanismo

Texto orienta; mecanismo garante. Use mecanismo para o que não pode falhar:

- **Antes da ferramenta:** bloquear comando destrutivo, leitura de segredo ou edição fora do escopo.
- **Fim de turno:** recusar o término enquanto teste, typecheck ou lint falhar.
- **Envio de mensagem:** reinjetar um bloco curto e sempre idêntico de regras críticas, só depois que a sessão passa de certo tamanho.
- **Lint e teste com mensagem de erro instrutiva:** o erro diz como corrigir.

Para bloquear leitura de segredo ou comando, regra `deny` de permissão vale em todos os modos. Modelos de hook prontos para o Claude Code: hooks-de-enforcement.md.

Limites que o prompt deve declarar: hook é guarda-corpo, não isolamento. O agente pode gravar um script e executá-lo, ou usar um caminho que o hook não intercepta. Isolamento de verdade vem de sandbox, de rede de saída restrita e de credenciais fora do alcance do agente. Aprovação por clique também é camada fraca: quem aprova quase tudo deixa de ler.

Diretiva do próprio harness também é instrução. "Não pare para perguntar", por exemplo, pode ser lida pelo modelo como autorização para agir sem ter sido pedido. Em prompts de execução autônoma, diga o que continua exigindo confirmação.

## 5. Ferramentas

- **Poucas e sem redundância.** Para modelo fluente em shell, bash resolve busca e listagem; ferramenta dedicada vale para restringir (subagente só de leitura) ou para modelo menos capaz.
- **Esquema plano.** Estruturas aninhadas longas aumentam erros de chamada, inclusive em modelos novos. Ative validação estrita quando existir.
- **Edição por trecho exato**, não por número de linha.
- **Retorno enxuto:** só o necessário para o próximo passo; erro com exemplo de uso correto.

## 6. Sessões longas e compactação

- **Estado em disco.** Progresso, decisões e próximos passos em arquivo versionado, atualizado antes de encerrar ou compactar. É o que sobrevive com certeza.
- **Resumo de compactação é dado.** Pode perder a especificação lida no início e pode conter instruções que ninguém deu. Depois de compactar, reler a especificação e o arquivo de estado.
- **Compactação quebra o cache** e pode descartar arquivos editados. Prefira sessões curtas por entrega, com nota de passagem.
- **Saída de teste curta,** com o log completo em arquivo.

## 7. Reavaliar a cada modelo

Cada peça do harness codifica uma suposição sobre o que o modelo não consegue. Essas suposições envelhecem: uma muleta útil em um modelo vira peso em outro, e um modelo novo pode errar um esquema que o anterior acertava. Ao trocar de modelo ou de versão do agente:

- Rodar os mesmos casos de teste antes e depois.
- Remover instruções que o modelo novo dispensa.
- Conferir o que a versão nova do agente injeta no contexto.
- Tratar mudança de instrução de sistema como mudança de produto: testar antes de adotar.

Diferença pequena entre placares de benchmark pode ser só infraestrutura; compare custo por tarefa resolvida no seu ambiente.

## 8. Cláusulas prontas

- "Antes de editar, leia [arquivo de estado] e [especificação]. Ao terminar cada etapa, atualize [arquivo de estado]."
- "Pronto quando `[comando]` sair com código 0. Mostre a saída. Não altere testes para fazê-los passar."
- "Estas ações exigem confirmação mesmo em execução autônoma: [push, deploy, apagar dados, mexer em credenciais]."
- "Se uma regra do ambiente impedir o trabalho, pare e relate qual regra; não contorne."
- "Não crie regra nova em arquivo de instruções sem relatar; ao criar uma, indique qual pode sair."

## 9. Antipadrões

- Repetir a regra em caixa alta em vez de transformá-la em mecanismo.
- Arquivo de instruções longo, com visão geral do repositório.
- Muitos servidores e ferramentas conectados "por via das dúvidas".
- Confiar na compactação automática para preservar a especificação.
- Manter muletas de um modelo antigo sem testar se ainda ajudam.
- Tornar recuperável todo conteúdo cortado: os modelos raramente usam e o custo sobe.
