# Modelos, preços e economia de tokens

> Preços conferidos nas páginas oficiais em 23/12/2026 (Claude) e 19/12/2026 (OpenAI e Google), em dólares por milhão de tokens, tarifa padrão. Mudam com frequência e têm variações (contexto longo, lote, modo rápido, região): confirme na página do fornecedor antes de decidir.

## Conteúdo

1. Tabela de preços
2. Como escolher modelo e esforço
3. A métrica certa: custo por tarefa resolvida
4. Cache de prompt
5. Higiene de sessão
6. Compressão de prompts
7. Cuidados por família de modelo

## 1. Tabela de preços

| Modelo | Entrada | Saída | Leitura de cache |
|---|---|---|---|
| Claude Fable 5.2 | 8,00 | 40,00 | 0,20 |
| Claude Opus 5.6 | 4,00 | 20,00 | 0,20 |
| Claude Sonnet 5.6 | 2,00 | 10,00 | 0,10 |
| Claude Haiku 5.5, prompt até 100 mil tokens | 0,10 | 0,50 | 0,01 |
| Claude Haiku 5.5, prompt acima de 100 mil tokens | 0,50 | 2,50 | 0,05 |
| OpenAI GPT-6.2 Astra | 8,00 | 40,00 | 0,40 |
| OpenAI GPT-6.2 Sol | 2,00 | 10,00 | 0,10 |
| Google Gemini 4 Carbon | 4,00 | 20,00 | consultar |
| Google Gemini 4 Neon | 3,00 | 15,00 | consultar |
| Google Gemini 4 Hydrogen | 1,50 | 7,50 | consultar |

Observações que mudam a conta:

- **Opus 5.5 e Sonnet 5.5** seguem disponíveis pelo mesmo preço. Fique neles só por motivo concreto: Opus 5.6 exige retenção de dados de 30 dias, o que impede o uso com retenção zero não autorizada.
- **Saída custa 5 vezes a entrada** em todos os modelos da tabela, e o raciocínio é cobrado como saída.
- **Claude:** lote assíncrono tem 50% de desconto; a janela de 1 milhão de tokens tem preço padrão, exceto no Haiku 5.5, que cobra mais acima de 100 mil tokens de prompt.
- **OpenAI:** acima de 272 mil tokens de entrada vale uma tarifa de contexto longo, mais cara.
- **Tokenizador:** os modelos Claude a partir do 4.7 produzem cerca de 30% mais tokens para o mesmo texto que os anteriores. Compare custo por tarefa, não por token.

## 2. Como escolher modelo e esforço

- **Comece pelo menor modelo que acerta de primeira** no seu teste, com esforço médio. Suba um degrau só depois de uma falha medida.
- **Tarefa mecânica e delimitada** (renomear, converter formato, classificar): modelo pequeno.
- **Implementação com especificação clara:** modelo intermediário.
- **Arquitetura, depuração difícil, plano de risco, síntese de várias frentes:** modelo de topo, e só para essa parte.
- **Esforço antes de modelo:** para reduzir custo ou latência, baixe primeiro o nível de esforço. Texto pedindo para pensar menos vem depois, e testado.
- **Padrões atuais:** Sonnet 5.6, Opus 5.6 e Haiku 5.5 usam médio quando nada é informado (o Sonnet 5.5 usava alto); no Fable 5.2 comece no alto. O mesmo nível não equivale entre versões: teste de novo, inclusive o baixo.
- **Esforço máximo** só quando um teste mostrar ganho.

## 3. A métrica certa: custo por tarefa resolvida

Prompt curto não é sinônimo de conta menor. O que importa é a soma de entrada, cache, raciocínio e saída em todas as tentativas até o resultado passar no critério.

- **Retrabalho é o maior custo.** Cada rodada de correção paga de novo saída e raciocínio, que são a parte cara, e arrasta o histórico inteiro. Em uma simulação com esses preços, um pedido vago que exige três correções custa cerca de 3 vezes o pedido bem especificado; com uma perda de cache no meio, cerca de 4 vezes.
- **O desperdício cresce com o modelo.** O multiplicador é parecido em qualquer faixa, mas o valor absoluto acompanha o preço.
- **Consequência para o prompt:** especificação completa no primeiro turno, ponteiros exatos para os arquivos e critério de pronto verificável.

## 4. Cache de prompt

Na API da Anthropic:

| Operação | Preço em relação à entrada |
|---|---|
| Escrita, validade de 5 minutos | 1,25 vez |
| Escrita, validade de 1 hora | 2 vezes |
| Leitura | de 0,025 a 0,1 vez, conforme o modelo |

- **O cache de 5 minutos se paga após uma leitura; o de 1 hora, após duas.** Chamadas com intervalo maior que 5 minutos pedem a validade de 1 hora.
- **O cache é por prefixo.** Qualquer mudança no início invalida tudo o que vem depois. Conteúdo estável no topo, com serialização sempre igual; data, hora, estado e mensagem do usuário no fim.
- **O que costuma quebrar o cache:** trocar de modelo, mudar o conjunto de ferramentas, editar turnos antigos, inserir conteúdo variável no início.
- **Pausa longa custa caro:** se o diagnóstico humano de um erro passa da validade, o turno seguinte reescreve a conversa inteira no cache.
- **Há tamanho mínimo de prefixo e limite de pontos de cache;** variam por modelo.

## 5. Higiene de sessão

A qualidade cai bem antes de a janela encher, e a compactação automática costuma agir tarde.

| Situação | Ação |
|---|---|
| Nova tarefa sem relação com a anterior | Limpar a sessão |
| A última tentativa saiu errada | Voltar ao ponto anterior em vez de corrigir por cima |
| Tarefa longa chegando à metade da janela | Compactar com foco declarado, ou gravar o estado em arquivo e abrir sessão nova |

Os comandos variam por agente; no Claude Code são `/clear`, `/rewind` e `/compact <foco>`.

## 6. Compressão de prompts

- **Manual, em instruções de sistema e arquivos do repositório:** trocar prosa redundante por listas curtas, usar o termo técnico exato em vez de explicá-lo e trocar trecho copiado por ponteiro de arquivo e linha. Costuma cortar de 20% a 40% sem perda.
- **Automática, em pipelines de RAG:** existem compressores extrativos que removem tokens de pouco valor antes da inferência. Só adote com medição no seu caso.
- **Limite:** não comprima o que define o critério de pronto, o escopo e as restrições.

## 7. Cuidados por família de modelo

Mudam a cada versão; trate como hipóteses a testar.

- **Claude recentes:** não aceitam prefill de assistente nem parâmetros de amostragem (temperature, top_p, top_k); o raciocínio é adaptativo, se controla pelo esforço e, em Opus 5.6 e Sonnet 5.6, não pode ser desligado. Uso forçado de ferramenta é recusado. Seguem instruções ao pé da letra: regra herdada de modelo antigo ("verifique de novo", "pense com cuidado") vira custo. Em JSON com análise, peça a justificativa antes do resultado.
- **OpenAI recentes:** menos receita passo a passo; defina o critério de conclusão para evitar pausas pedindo aprovação; limite a verbosidade.
- **Gemini recentes:** o limite de tokens de saída inclui o raciocínio; para economizar, baixe o nível de raciocínio em vez de apertar o limite de saída.
- **Ao trocar de modelo,** rode os mesmos casos de teste antes e depois, e remova o que o modelo novo dispensa.
