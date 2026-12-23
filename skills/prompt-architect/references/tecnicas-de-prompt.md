# Técnicas de prompt: o que usar, o que evitar e por quê

> Revisado em 23/12/2026. Os números vêm de estudos de 2022 a 2026, vários com modelos já substituídos: use como direção e teste no seu caso.

## Conteúdo

1. Por que um prompt razoável falha
2. Componentes de um prompt
3. Técnicas: quando usar e quando evitar
4. Exemplos (few-shot)
5. Formato e delimitadores
6. Entrada bruta ou ditada
7. Antes e depois

## 1. Por que um prompt razoável falha

| Mecanismo | O que acontece | Regra para o prompt |
|---|---|---|
| Contexto demais | A precisão cai bem antes do limite da janela; trecho parecido e irrelevante atrapalha mais que texto sem relação | Incluir só o que muda a resposta; cortar o tangencial |
| Meio do contexto | Fatos no início e no fim são mais aproveitados que os do meio, sobretudo em síntese longa | Instrução e pergunta nas pontas; material de consulta no meio |
| Regras demais | A obediência cai com o número de regras simultâneas, mesmo com poucos tokens; sob carga, o modelo passa a omitir | Entregar só as regras da etapa atual; o resto sob demanda |
| Especificação em pedaços | Completar o pedido ao longo de vários turnos derruba o resultado: o modelo chuta cedo e se prende ao próprio erro | Especificação completa no primeiro turno; se desandou, recomeçar em sessão limpa |
| Raciocínio forçado | Em modelos com raciocínio nativo, "pense passo a passo" rende pouco ou piora, e custa latência | Ajustar o esforço pelo parâmetro do modelo; não pedir o raciocínio transcrito |
| Persona brilhante | Não aumenta acerto factual | Usar papel só para tom, público e critério de prioridade |
| Autorrevisão sem evidência | "Revise sua resposta" troca acertos por erros com frequência | Verificador externo: teste, compilador, schema, revisor com contexto limpo |

## 2. Componentes de um prompt

Use só os que a tarefa pede.

| Componente | Quando incluir |
|---|---|
| Objetivo e motivo | Sempre. O motivo permite acertar os casos não previstos |
| Contexto e fontes | Fatos, arquivos, versões e decisões que o modelo não deduz sozinho |
| Papel ou critério de qualidade | Revisão, comunicação e escolhas com prioridade explícita |
| Restrições | Risco de sair do escopo, de prolixidade ou de quebrar contrato; com a razão |
| Exemplos | Formato estrito, classificação sutil, tom de marca |
| Critério de pronto e formato | Sempre em código, dados e automação |

Teste rápido: um colega competente e recém-chegado entenderia o pedido sem perguntar? Se ele hesitaria, o modelo também hesita. No outro extremo, árvore de "se isto, então aquilo" em prosa gasta o orçamento de regras e desperdiça o planejamento do modelo.

## 3. Técnicas: quando usar e quando evitar

| Técnica | Usar | Evitar |
|---|---|---|
| Instrução direta estruturada, sem exemplos | Padrão inicial em modelos atuais | Formato muito atípico ou voz editorial específica |
| Exemplos | Alinhar formato, tom e casos de borda | Quando o exemplo contradiz a regra escrita; em ferramenta ou tarefa aberta, onde prende o modelo ao que foi mostrado (prefira parâmetros expressivos e critério) |
| Decomposição em etapas com validação | Migração, relatório extenso, várias dependências | Tarefa que cabe em um turno |
| Esforço de raciocínio maior | Arquitetura, depuração difícil, planejamento | Tarefa mecânica; pedir o raciocínio transcrito |
| Várias execuções e votação | Auditoria crítica, alto risco | Uso interativo sensível a custo |
| Laço com ferramenta real (teste, busca, compilador) | Engenharia de software, pesquisa | Sem teto de voltas ou sem sinal objetivo |
| Otimização automática de prompt | Alto volume com métrica e conjunto de avaliação | Sem conjunto de avaliação confiável |

## 4. Exemplos (few-shot)

- De 3 a 5 exemplos variados, incluindo casos de fronteira.
- Equilibrar as categorias e não agrupar uma classe inteira no fim: a ordem e o rótulo mais frequente enviesam a resposta.
- O ganho vem de mostrar o formato e o conjunto de respostas possíveis; por isso o exemplo precisa ter exatamente a forma desejada.
- Exemplos estáticos vão no trecho estável do prompt, para aproveitar o cache.

## 5. Formato e delimitadores

- **Um sistema de delimitadores por prompt.** Tags XML para Claude em tarefas com várias partes; Markdown para pedidos curtos e para outros modelos. Nenhum formato vence em todos os casos, mas misturar piora.
- **Material longo antes, pergunta depois,** ligada por uma frase de referência ("Com base nos documentos acima...").
- **Instrução positiva com motivo.** "Escreva em parágrafos corridos, porque o texto será lido em voz alta" funciona melhor que "não use listas".
- **O formato do prompt contamina a saída.** Prompt cheio de listas e negrito gera resposta em tópicos; para prosa, escreva em prosa.

## 6. Entrada bruta ou ditada

Modelos reconhecem que um pedido é ambíguo quando perguntados, mas no modo de resposta quase nunca perguntam: escolhem uma interpretação e seguem. Pensar mais não resolve a lacuna; só refina a premissa errada. Por isso:

1. Declarar a natureza da entrada ("transcrição de áudio" ou "rascunho informal") e descartar hesitações e repetições.
2. Conferir as lacunas: tempo (data, prazo, fuso), identidade (qual usuário, qual sistema), versão, escopo, sentido dos termos e ambiente. Em código, também comparação (maior ou maior-ou-igual), ordenação, coleção vazia e atomicidade.
3. Detalhe reversível: adotar a opção mais simples e declarar a premissa. Lacuna que muda o comportamento: perguntar antes, de 1 a 4 perguntas de múltipla escolha com recomendação.
4. Em extração, campo ausente recebe `null` ou "não informado"; nunca um valor inferido.

## 7. Antes e depois

| Pedido comum | Versão que acerta de primeira | O que ela evita |
|---|---|---|
| "O login está quebrando, conserta." | "Usuários caem no login quando o token de acesso expira. Leia @src/auth/refresh.ts e @tests/auth.spec.ts antes de propor mudança. Escreva um teste que reproduza a falha e aplique a correção mínima, sem refatorar arquivos vizinhos. Pronto quando `npm test auth` passar; mostre a saída." | Exploração às cegas e término sem prova |
| "Crie um dashboard bonito de vendas." | "Antes de codificar, proponha 4 direções visuais em uma linha cada (cor de fundo, cor de destaque, tipografia). Depois da minha escolha, implemente só os componentes em @src/components/ui, sem criar tokens novos." | Centenas de linhas de interface descartadas |
| "Tire os números dessa ata." | "A entrada é uma transcrição com repetições. Devolva um JSON com decisões, ações (responsável, tarefa, prazo) e riscos. Campo não dito recebe null; não infira prazo nem responsável." | Dado inventado e texto de enchimento |
| "Preciso de um agente que pesquise concorrentes." | "Faça até 5 perguntas curtas sobre fontes obrigatórias, custo por execução, frequência e formato final. Depois grave a especificação em SPEC.md com o padrão mais simples que atende e os limites de chamadas." | Arquitetura decidida antes dos requisitos |
