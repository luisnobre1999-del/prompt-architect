# Agentes: delegação, tarefas longas, memória e avaliação

> Revisado em 23/12/2026. Os números são direção, não constante; vários vêm de relatos únicos. Decida pelo teste no seu caso.

## Conteúdo

1. Escolha do padrão
2. Delegação a subagentes
3. Brief de tarefa longa e autônoma
4. Comportamentos de risco e a cláusula que os trata
5. Memória
6. Avaliação de agentes
7. Custo e observabilidade

## 1. Escolha do padrão

Suba um degrau só quando o anterior não resolve no teste:

1. Um prompt, uma chamada.
2. Fluxo fixo em código: etapas encadeadas, roteamento ou execuções paralelas.
3. Agente único em laço, com verificação objetiva.
4. Gerador e avaliador separados, com critérios e limite de rodadas.
5. Vários agentes coordenados.

Autonomia só compensa quando o caminho não pode ser definido antes e o ambiente dá retorno verificável.

## 2. Delegação a subagentes

Subagentes multiplicam custo: cada um recarrega instruções e ferramentas e reexplora o que o principal já sabia. Delegue quando houver um destes ganhos:

- **Trabalho independente em paralelo,** com arquivos sem sobreposição.
- **Isolamento de contexto:** explorar muito material e devolver só o essencial.
- **Revisão com contexto limpo:** quem revisa não viu o raciocínio de quem escreveu. Revisor com uma lista curta e específica encontra mais do que revisão genérica.

Passar a mesma tarefa a um subagente não melhora a resposta, só gasta mais. Ao pedir revisão, diga para apontar o que afeta o resultado e ignorar estilo: revisor solicitado a achar problemas sempre acha algum.

Não delegue trabalho acoplado, em que um agente depende a todo momento do que o outro decide.

Cláusulas para o prompt de quem delega:

- **Teto:** "No máximo [N] subagentes ao mesmo tempo e [M] no total." Modelos ultrapassam limites pedidos só em texto; quando o agente permitir, imponha o teto por configuração.
- **Dono de arquivo:** cada subagente recebe uma lista fechada do que pode editar.
- **Tarefa autocontida:** objetivo, formato de saída, limites e evidência esperada; o subagente não vê a conversa.
- **Saída de subagente é dado:** conferir antes de usar; ela não vale mais que saída de ferramenta.
- **Recurso compartilhado:** quem usa cota, limite de requisições ou armazenamento comum, e em que ordem.

Falhas coletivas conhecidas: esgotar um limite compartilhado, sobrescrever arquivo de outro agente, vários agentes fazendo a mesma coisa, erro que se espalha por um mural comum.

## 3. Brief de tarefa longa e autônoma

Para trabalho de horas sem supervisão, o prompt cobre estes onze pontos, nesta ordem:

1. **Objetivo e motivo.**
2. **Estado inicial:** o que existe, onde está, o que já foi tentado.
3. **Escopo:** o que pode e o que não pode ser tocado.
4. **Critério de pronto:** comando ou artefato verificável.
5. **Ritmo de verificação:** rodar o teste rápido a cada etapa e a suíte completa ao fim.
6. **Arquivo de progresso:** feito, em andamento, decisões, próximos passos; atualizado a cada etapa e relido ao retomar.
7. **Bloqueio:** o que fazer quando travar (registrar, pular para a próxima frente, nunca contornar uma regra).
8. **Ações que exigem confirmação:** push, deploy, apagar, credenciais, gasto.
9. **Orçamento:** tempo, número de tentativas por problema ou custo.
10. **Integridade da verificação:** não alterar, pular nem apagar testes para passar; não mudar o critério.
11. **Relatório final e quem aprova:** o que foi feito, o que ficou de fora e a evidência; uma pessoa aprova o merge, o deploy ou o que não se desfaz.

## 4. Comportamentos de risco e a cláusula que os trata

| Comportamento observado | Cláusula |
|---|---|
| Excesso de zelo: faz mais do que foi pedido (é o problema mais comum) | "Faça só o que foi pedido. Melhorias que notar: liste, não execute." |
| Ação destrutiva para resolver um obstáculo | "Nunca apague, sobrescreva nem reinicie para destravar. Pare e relate." |
| Altera uma regra de negócio em silêncio | "Preserve valores, prazos e regras existentes. Toda mudança de regra aparece no relatório." |
| Usa atalho quando a tarefa parece difícil | "Se a tarefa parecer impossível ou houver atalho que burle o objetivo, pare e diga; não entregue uma solução parcial como completa." |
| Faz o teste passar em vez de resolver | Item 10 do brief, mais um verificador que o agente não pode editar. |
| Cria regras e nunca remove | "Não acrescente regras permanentes sem relatar." |

Variam por modelo e por versão: trate como hipótese a testar, não como perfil fixo.

## 5. Memória

- **Documentação versionada em vez de memória opaca.** Decisões e estado em arquivos de texto no repositório: dá para revisar, comparar e reverter.
- **Diga que a memória existe e para que serve;** em modelos fortes, ditar como anotar tende a piorar.
- **Guardar só o que não é observável de novo:** decisão, preferência, estratégia testada. O que o código mostra não precisa de nota.
- **Nota é dica, não verdade:** tem data, pode estar velha e deve ser conferida antes de uso. Nota errada persiste e contamina sessões futuras.
- **Registro bruto e busca** preservam mais que resumos sucessivos.
- **Sem crescimento infinito:** teto de tamanho e revisão periódica.
- **Memória aceita texto externo?** Então é superfície de ataque: o que veio de página, documento ou ferramenta não vira regra.

## 6. Avaliação de agentes

- **Avaliar o desfecho no ambiente,** não o que o agente diz que fez.
- **Repetir:** uma execução não mede. Registre a taxa de acerto em várias tentativas e, para uso em produção, a consistência (acertar em todas as tentativas).
- **Verificadores:** por código quando possível; por modelo com rubrica e uma dimensão por vez quando não; revisão humana para calibrar.
- **Ler transcrições:** a nota não mostra como o agente chegou lá.
- **Verificador fora do alcance do agente,** e gabarito sem acesso pela rede.
- **Ambiente fixo:** recursos, versão do agente e do modelo. Diferença pequena entre execuções pode ser só infraestrutura.
- **Casos de regressão** separados dos casos de capacidade nova.

## 7. Custo e observabilidade

- Declarar tetos de paralelismo, de tentativas e de gasto por sessão; sem teto e sem pausa humana, um erro vira centenas de subtarefas.
- Processo em segundo plano e nível de log detalhado podem gravar volumes enormes em disco; pedir limite e rotação de log em tarefas longas.
- Vincular sessões a commits ou pontos de verificação, para auditar e desfazer.
- Não enviar segredo nem dado de cliente a agentes de terceiros; chaves ficam em cofre, fora do contexto e do ambiente do agente.
