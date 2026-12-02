# evidence-driven-investigation (resumo em português)

Uma Skill no formato aberto [Agent Skills](https://agentskills.io/specification)
que faz um agente de IA investigar com disciplina: separar o que observou do
que inferiu, testar hipóteses concorrentes, manter desconhecidos e contradições
visíveis e **calcular** se o trabalho está concluído, em vez de declarar.

Funciona com qualquer modelo. As instruções são Markdown; o mecanismo é um
ledger JSON e scripts Python que usam só a biblioteca padrão (Python 3.9+).

O README completo, em inglês, está em [README.md](README.md). A análise das
fontes (REA, POPPER, skills de método científico, boas práticas de Skills,
avaliação de agentes) e as decisões de arquitetura estão em português em
[docs/research-analysis.md](docs/research-analysis.md) e
[docs/architecture.md](docs/architecture.md).

## Em uma frase

O agente registra evidências, hipóteses, sondagens, desconhecidos,
contradições, obrigações e conclusões com IDs estáveis; os scripts recusam
registros incoerentes (por exemplo, fechar uma obrigação com evidência de
autoridade insuficiente) e o `evaluate_completion.py` calcula o estado final,
de `COMPLETE_VERIFIED` a `FAILED`.

## Modos

- **Leve**: tarefa simples; fazer, verificar, responder. Sem ledger.
- **Investigativo**: causa desconhecida, explicações concorrentes, engenharia
  reversa, depuração, análise exploratória.
- **Rigoroso**: afirmação extraordinária, matemática ou ciência, segurança,
  impacto alto, reprodutibilidade, pedido de prova ou auditoria.

Trabalho financeiro cujos valores serão pagos, contabilizados ou reportados
nunca é modo leve: com `--domain finance`, o estado não chega a COMPLETE sem
um teste de conservação executado (soma das parcelas igual ao valor original).

## Novidades da versão 1.2.0: premissas e números

Motivada pela segunda rodada de testes: no exercício de eletrônica (PDF sem
gabarito), a execução sem Skill foi a mais precisa e o modo Light ficou em
segundo; Investigative e Rigorous leram o secundário com derivação central como
se cada metade tivesse a tensão inteira, dobrando todos os resultados, e um
deles trocou uma capacitância calculada por um valor "conservador" duas vezes
maior. Agora:

- **Uma resposta por grandeza (gate G12)**: conclusões numéricas levam
  `--quantity --value --unit`; dois valores para a mesma grandeza impedem
  qualquer estado COMPLETE, e trocar um valor calculado exige evidência nova.
- **Premissa antes da aritmética (F10)**: um resultado que depende da leitura
  de uma figura (`--assumption A-0001`) não pode ser VERIFIED antes de a
  leitura ser confirmada por uma segunda leitura independente.
- **Domínio `engineering`**: cada valor numérico precisa de uma segunda rota de
  cálculo (outra fórmula, simulação) e de checagem de unidades ou ordem de
  grandeza (`numeric-result-checked`).
- **SKILL.md**: regras 13 e 14; no modo Light, a checagem de uma resposta
  numérica não pode repetir a dedução, e o esforço vai para ela, não para
  artefatos; no Rigorous, cautela não substitui procurar o erro.
- **Adaptador de engenharia** com armadilhas de retificadores (derivação
  central, frequência do ripple, PIV com capacitor, ponte, Zener).
- Novo exemplo `examples/circuit-from-figure` e novo caso de avaliação
  `case-09-rectifier-figures`, com esquemas só em imagem e nota por questão.
  O avaliador agora pontua cada valor com tolerância, separa erros por
  categoria (interpretação, aritmética, fórmula, unidade) e resume por questão.

## Versão 1.1.0: premissas e código

Motivada por um teste real (automação de um rateio a partir de planilhas que
não foram fornecidas): as respostas declaravam uma coluna ou uma regra como
DESCONHECIDA e, logo depois, codificavam uma escolha específica; e um modo
classificava o trabalho como BLOCKED enquanto o código gerava um arquivo com
aparência de final. Agora:

- **Registro de premissas** (`A-0001`, `record_assumption.py`): todo valor
  adotado sem confirmação tem identificador, a evidência em que se apoia
  (obrigatória quando crítica), o desconhecido que substitui e os lugares onde
  o código o aplica, marcados com `ASSUMPTION A-0001`. Só é confirmado com
  evidência nova: o requisito que sugeriu o valor não o confirma.
- **Gate G9**: premissa crítica provisória, ou contradita, impede qualquer
  estado COMPLETE_*.
- **Gate G10, consistência entre ledger e código**: o `evaluate_completion.py`
  varre o código e falha quando um valor provisório aparece sem marcação,
  quando há marcador de premissa inexistente ou rejeitada, ou quando um local
  declarado não existe.
- **Gate G11, domínio financeiro**: sem obrigação crítica `amounts-conserved`
  fechada por `reconciliation-check`, não há estado COMPLETE_*.
- **Rótulo da entrega**: `FINAL`, `FINAL_WITH_LIMITATIONS` ou `NOT_VALIDATED`
  (protótipo não validado), calculado a partir do estado e mostrado nos
  relatórios. Enquanto for `NOT_VALIDATED`, o programa recusa gerar o resultado
  final ou marca cada saída como NÃO VALIDADA.
- **Quando faltam os arquivos**: o `SKILL.md` pede ponto único de
  configuração, guarda, fixtures sintéticas, testes (incluindo conservação) e
  stubs no lugar de imitações, em vez de uma falsa versão final.
- Novo exemplo `examples/missing-inputs-allocation`, novo caso de avaliação
  `case-08-missing-inputs` e `evals/consolidate_runs.py`, que une as conversas
  exportadas em um único arquivo no formato `EXECUÇÃO: 01_sem_skill`.

Detalhes: [CHANGELOG.md](CHANGELOG.md) e
[references/assumption-register.md](references/assumption-register.md).

## Instalação rápida

```
python tools/package_skill.py evidence-driven-investigation
```

Descompacte `dist/evidence-driven-investigation-1.2.0.zip` em
`~/.claude/skills/` (Claude Code) ou na pasta de skills do seu agente.

## Testes

```
cd evidence-driven-investigation
python -m unittest discover -s tests
```

## O que este projeto não afirma

Não torna modelos infalíveis, não garante descoberta científica, não substitui
especialistas, não transforma evidência fraca em prova, não elimina
alucinações, não fornece ferramentas de domínio e não substitui validação
experimental, formal ou humana. Os scripts verificam coerência, não verdade.
