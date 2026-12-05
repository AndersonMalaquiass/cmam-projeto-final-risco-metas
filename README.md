# Projeto Final CMAM: base de projetos do Banco Mundial avaliados pelo IEG

Cópia fixa da base usada no Projeto Final da disciplina **Construção de Modelos de Aprendizado de Máquina**
(Residência Tecnológica em Engenharia de Software Inteligente, FACOM/UFMS). O projeto treina um modelo que
**prevê o risco de uma meta não ser atingida**.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `projetos_banco_mundial_ieg.csv` | 7.863 projetos encerrados do Banco Mundial com avaliação final do IEG (Independent Evaluation Group), um projeto por linha |
| `coletar_base_banco_mundial.py` | Script que gerou o CSV a partir da API pública (`python coletar_base_banco_mundial.py`) |

Leitura direta no notebook:

```python
import pandas as pd
URL = "https://raw.githubusercontent.com/AndersonMalaquiass/cmam-projeto-final-risco-metas/main/projetos_banco_mundial_ieg.csv"
df = pd.read_csv(URL)
```

## Colunas

- **Conhecidas na aprovação do projeto** (usadas como atributos): `regiao`, `pais`, `instrumento`, `linha_produto`,
  `macrossetor`, `categoria_ambiental`, `compromisso_total_usd`, `compromisso_ida_usd`, `custo_total_projeto_usd`,
  `tipo_financiamento`, `ano_fiscal_aprovacao`, `setor_principal_pct`, `n_setores`, `n_temas`, entre outras.
- **Avaliação ex post** (`ieg_*`): `ieg_desfecho` gera a variável-alvo (*Moderately Unsatisfactory*, *Unsatisfactory*
  ou *Highly Unsatisfactory* = meta em risco). As demais colunas `ieg_*`, a `data_encerramento_efetiva` e o
  `objetivo_pdo` existem só depois do resultado (ou podem ter sido revisados) e **não devem ser usados como atributos**,
  porque causariam vazamento de dados.

## Fonte e licença

Dados extraídos em 04/12/2026 da API de projetos do Banco Mundial
(<https://search.worldbank.org/api/v2/projects>), recorte `status = Closed` com avaliação do IEG.
Fonte: **The World Bank, Projects & Operations / Independent Evaluation Group**, licença
[Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
Os nomes das colunas foram traduzidos e alguns campos foram achatados. O conteúdo não foi alterado.
