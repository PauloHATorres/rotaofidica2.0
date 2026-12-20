# Rota Ofídica 2.0

Pesquisa acadêmica de visão computacional aplicada ao reconhecimento preliminar de serpentes e à orientação de acesso ao atendimento. Repositório separado do MVP.

## Começar no Kaggle

Crie um notebook Python privado com Internet habilitada e Accelerator=None (CPU). Execute em uma célula:

```python
!git clone https://github.com/PauloHATorres/rotaofidica2.0.git /kaggle/working/rotaofidica2-code
!python -u /kaggle/working/rotaofidica2-code/scripts/coleta_automatica.py
```

Se a pasta já existir, atualize antes de executar:

```python
!git -C /kaggle/working/rotaofidica2-code pull --ff-only
!python -u /kaggle/working/rotaofidica2-code/scripts/coleta_automatica.py
```

Alternativa: importar `notebooks/rota_ofidica_2_coleta_automatica.ipynb` pelo menu File > Import Notebook.

Os resultados ficam em `/kaggle/working/rota_ofidica_2_v030`:
- `resumo.json`: contagens e lacunas;
- `manifesto.csv`: metadados, licenças, autoria, hashes;
- `candidatas/` e `suspeitas/`: conjuntos distintos;
- `auditoria_amostral.csv`: amostra para auditoria;
- `coleta.sqlite`: estado da coleta.

Use Save Version > Save & Run All para executar em segundo plano. Salve os outputs privadamente; para continuar em outra sessão, copie integralmente o output anterior de /kaggle/input para /kaggle/working/rota_ofidica_2_v030 antes de rodar. Não publique os novos holdouts ou imagens de pesquisa sem revisão.

## Estado

Versão preliminar 0.3.0, correção do erro de resposta acima do limite observado em 19/12/2026), até 600 candidatas de desenvolvimento, sujeitas à disponibilidade. Testes locais simulados passaram; execução real no Kaggle ainda não foi confirmada. Não há curadoria semântica por modelo nesta versão. Não usa dados para diagnóstico clínico. O código preserva o bloqueio por IDs do holdout histórico; sem imagens históricas não há garantia de ausência de cópias visuais. Coleta em escala deve migrar para exportações oficiais; API usada para rodada limitada.

A versão 0.1 em archive é histórica e não deve ser usada para a coleta atual.

Fontes: [iNaturalist Open Data](https://github.com/inaturalist/inaturalist-open-data), [práticas da API](https://www.inaturalist.org/pages/api+recommended+practices), [Kaggle Notebooks](https://www.kaggle.com/docs/notebooks).

## Correção crítica 20/12/2026

A rodada 0.2.1 obteve 270 candidatas mas a lista O continha taxa não-serpentes. Não treinar nem combinar a pasta antiga sem auditoria. A nova rodada consulta IDs taxonômicos resolvidos e verifica ancestralidade e classe de cada observação. Saída segregada em `rota_ofidica_2_v030`, diagnóstico em `taxonomia_diagnostico.json`. Testes simulados passaram; execução real pendente.
