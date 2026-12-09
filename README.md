# Análise Estratégica de Logística — Olist 🚚

Projeto desenvolvido em parceria com a **Semantix**, investigando como atrasos na entrega afetam a receita e a fidelização de clientes no e-commerce brasileiro.

---

## Sumário

1. [O Problema](#o-problema)
2. [Por que isso importa](#por-que-isso-importa)
3. [Coleta de Dados](#coleta-de-dados)
4. [Modelagem e Análise](#modelagem-e-análise)
5. [O que encontramos](#o-que-encontramos)
6. [Dashboard](#dashboard)
7. [Conclusões](#conclusões)
8. [Como rodar o projeto](#como-rodar-o-projeto)

---

## O Problema

Entregar no prazo parece simples, mas no Brasil — com suas dimensões continentais e infraestrutura desigual — isso é um desafio real para qualquer e-commerce. A pergunta que guiou esse projeto foi:

> **Onde, quando e por que os pedidos atrasam? E qual é o custo disso para o negócio?**

Usando dados da Olist, analisamos pedidos reais feitos entre 2016 e 2018 para responder isso com dados — não com achismo.

---

## Por que isso importa

Atraso não é só inconveniente para o cliente, é prejuízo direto para o negócio:

- Clientes que têm uma má experiência na **primeira compra** raramente voltam.
- Os pedidos que mais atrasam tendem a ser justamente os de **maior valor**.
- Algumas regiões concentram o problema de forma desproporcional — o que indica que o gargalo tem padrão e tem solução.

---

## Coleta de Dados

Os dados vieram do dataset da Olist, disponível no Kaggle:

🔗 [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

Dados reais e anonimizados, com licença CC BY-NC-SA 4.0. Período: setembro de 2016 a outubro de 2018.

O projeto utilizou **3 arquivos CSV**:

| Arquivo | O que contém |
|---|---|
| `olist_customers_dataset.csv` | Estado e cidade de cada cliente |
| `olist_orders_dataset.csv` | Datas de compra, aprovação, despacho e entrega |
| `olist_order_items_dataset.csv` | Preço e frete por item de cada pedido |

Os arquivos foram carregados via `pandas.read_csv()`, com validação de nulos, tipos e consistência entre tabelas.

---

## Modelagem e Análise

### Tratamento dos dados

- Renomeação das colunas para português
- Conversão das colunas de data para `datetime`
- Filtragem apenas de pedidos com status `delivered`
- Merge entre as três tabelas por `order_id` e `customer_id`

### Variáveis criadas

| Variável | O que representa |
|---|---|
| `tempo_entrega_dias` | Dias entre compra e entrega real |
| `tempo_estimado_dias` | Dias entre compra e prazo prometido |
| `atrasado` | Flag: entregou depois do prometido? |
| `diferenca_prazo` | Quantos dias de diferença (positivo = atraso) |
| `receita_total` | Preço + frete por pedido |
| `mes_ano` | Período mensal para análise de sazonalidade |

### O que foi analisado

- Taxa geral de atraso na base
- Top 10 estados com maior incidência de atrasos
- Impacto financeiro: quanto da receita está vinculada a pedidos atrasados
- Ticket médio de pedidos no prazo vs. atrasados
- Sazonalidade mensal ao longo de 2017 e 2018
- Detecção de outliers de preço via método IQR e seu impacto logístico
- Tempo médio de aprovação e despacho (gargalos operacionais)
- Taxa de retorno de clientes que tiveram atraso na primeira compra

---

## O que encontramos

> Números calculados com **1 linha por pedido entregue**, de jan/2017 a ago/2018 (96.211 pedidos). Revisados na v2 do dashboard.

**8,1% dos pedidos chegaram atrasados** — 1 em cada 12.

**R$ 1,35 milhão em receita** está ligada a esses pedidos, 8,8% de um total de R$ 15,37 milhões analisados.

**Alagoas lidera o ranking de atrasos com 24%, 3x a média**, seguida por MA, PI, CE e SE. O Nordeste concentra os piores índices (14,4% contra 7,5% no Sudeste).

**Março de 2018 foi o pior mês, com 21,4% de atrasos** — acima até da Black Friday (novembro/2017, 14,3%). Algo saiu do controle operacionalmente naquele período.

**Atraso na primeira compra derruba a recompra.** Quem teve atraso no 1º pedido voltou a comprar 2,5% das vezes, contra 3,0% de quem recebeu no prazo: 17% menos.

**Os pedidos que atrasam são os mais caros.** Ticket médio dos atrasados: R$ 172,72 vs. R$ 158,64 dos no prazo (+9%). Os clientes mais valiosos estão sendo os mais prejudicados.

**SP e RJ concentram 49% da receita em pedidos atrasados.** A taxa é menor, mas o volume faz deles o maior impacto financeiro.

**Despacho demora 2,3 dias em média** entre aprovação do pagamento e envio ao transportador. Esse é um gargalo interno e controlável.

---

## Dashboard

### Versão 2 — Power BI

![Dashboard v2 - Power BI](images/dashboard_v2.png)

Refeito no **Power BI** para responder às perguntas do negócio, e não só exibir gráficos:
- **Títulos com a conclusão** de cada gráfico (ex.: "Nordeste lidera: AL atrasa 3x a média")
- **Uma cor de destaque** (laranja) só nos pontos críticos; o resto fica em cinza
- **KPIs com contexto**: cada número vem com a comparação que dá sentido a ele
- Filtros por **Região** e **Mês**
- Modelo com tabela calendário e **medidas DAX** (taxa de atraso, receita em risco, ticket, recompra, cores condicionais)

O projeto está na pasta [`powerbi/`](powerbi/) no formato **PBIP** (Power BI Project), compactado em `olist-v2-pbip.zip`. Para abrir:

```bash
python powerbi/preparar_dados_powerbi.py   # gera powerbi/fato_pedidos.csv
```

Depois descompacte `powerbi/olist-v2-pbip.zip` dentro de `powerbi/`, abra `olist-v2.pbip` no Power BI Desktop e, se necessário, ajuste o caminho do CSV em *Transformar dados > Configurações da fonte de dados*. As medidas DAX também estão em [`powerbi/medidas-dax.txt`](powerbi/medidas-dax.txt).

### Versão 1 — Looker Studio

A primeira versão do dashboard foi feita no Looker Studio: [acessar](https://datastudio.google.com/reporting/465991c2-4e21-4e44-8067-efa2f1b99d33). Na revisão para a v2, corrigi o gráfico de taxa de retorno, que exibia valores fora de escala, e passei a calcular tudo com uma linha por pedido.

---

## Conclusões

O problema de atraso na Olist não é genérico — ele tem endereço, tem época e tem causa. Isso é boa notícia, porque significa que dá para atacar com precisão.

As três frentes mais urgentes:

**1. Rever os parceiros logísticos no Norte e Nordeste.** Uma taxa de 24% em Alagoas, 3x a média, não é coincidência — é falha estrutural de cobertura regional.

**2. Cortar o tempo de despacho interno.** 2,3 dias entre aprovação e envio é muito. Automatizar esse passo reduz atrasos sem depender de transportadora.

**3. Proteger a primeira compra.** Se um pedido tem sinal de risco de atraso e é a primeira compra daquele cliente, vale qualquer esforço extra — o impacto na retenção justifica.

| Prioridade | Ação |
|---|---|
| 🔴 Alta | Revisar SLAs com transportadoras em AL, MA e PI |
| 🔴 Alta | Criar alerta para risco de atraso em primeiras compras |
| 🟡 Média | Automatizar o processo de despacho pós-aprovação |
| 🟡 Média | Reforçar capacidade logística em fevereiro/março |
| 🟢 Baixa | Política de compensação proativa para atrasos detectados |

---

## Como rodar o projeto

```bash
# Clone o repositório
git clone https://github.com/Bandeira1/Analise-Logistica-Olist.git
cd Analise-Logistica-Olist

# Instale as dependências
pip install pandas matplotlib seaborn

# Coloque os 3 CSVs da Olist na pasta Banco/ e rode
python analise_logistica_usuario.py
```

As visualizações serão salvas automaticamente na pasta `Graficos/`.

Para gerar os CSVs do Looker Studio:

```bash
python exportar_looker.py
```

Os arquivos serão salvos em `Banco/looker/`.

---

*Projeto desenvolvido em parceria com a Semantix — Data Analytics & Business Intelligence*
