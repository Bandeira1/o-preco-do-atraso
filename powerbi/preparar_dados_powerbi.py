"""Gera a base do dashboard v2 (Power BI): uma linha por pedido entregue.

Uso (na raiz do repositório, com os CSVs da Olist em Banco/):
    python powerbi/preparar_dados_powerbi.py

Saída: powerbi/fato_pedidos.csv (separador ';' e decimal ',', para o Power BI em pt-BR).
No Power BI, aponte a fonte da tabela fato_pedidos para esse arquivo.
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
BANCO = RAIZ / "Banco"
SAIDA = Path(__file__).resolve().parent / "fato_pedidos.csv"

REGIOES = {
    "Norte": "AC AP AM PA RO RR TO",
    "Nordeste": "AL BA CE MA PB PE PI RN SE",
    "Centro-Oeste": "DF GO MT MS",
    "Sudeste": "ES MG RJ SP",
    "Sul": "PR RS SC",
}
UF_REGIAO = {uf: reg for reg, ufs in REGIOES.items() for uf in ufs.split()}

clientes = pd.read_csv(BANCO / "olist_customers_dataset.csv")
pedidos = pd.read_csv(BANCO / "olist_orders_dataset.csv")
itens = pd.read_csv(BANCO / "olist_order_items_dataset.csv")

datas = [
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]
for col in datas:
    pedidos[col] = pd.to_datetime(pedidos[col], errors="coerce")

# Só pedidos entregues, com o cliente e a UF
base = pedidos.merge(
    clientes[["customer_id", "customer_unique_id", "customer_state", "customer_city"]],
    on="customer_id",
    how="left",
)
base = base[base["order_status"] == "delivered"].copy()

# Receita = preço + frete, somados por pedido (1 linha por pedido, sem duplicar)
receita = itens.groupby("order_id")[["price", "freight_value"]].sum()
receita["receita"] = receita["price"] + receita["freight_value"]
base = base.merge(receita[["receita"]], left_on="order_id", right_index=True, how="left")

base["atrasado"] = (
    base["order_delivered_customer_date"] > base["order_estimated_delivery_date"]
).astype(int)
base["dias_despacho"] = (base["order_delivered_carrier_date"] - base["order_approved_at"]).dt.days
base["dias_entrega"] = (base["order_delivered_customer_date"] - base["order_purchase_timestamp"]).dt.days

# Recompra: o cliente fez mais de um pedido entregue?
base = base.sort_values("order_purchase_timestamp")
base["primeira_compra"] = (base.groupby("customer_unique_id").cumcount() == 0).astype(int)
total_pedidos = base.groupby("customer_unique_id").size()
base["cliente_voltou"] = base["customer_unique_id"].map(total_pedidos > 1).astype(int)

base["regiao"] = base["customer_state"].map(UF_REGIAO)

# Período com volume consistente: jan/2017 a ago/2018 (2016 tem poucos pedidos de teste)
base = base[
    (base["order_purchase_timestamp"] >= "2017-01-01")
    & (base["order_purchase_timestamp"] < "2018-09-01")
]

fato = pd.DataFrame(
    {
        "id_pedido": base["order_id"],
        "id_cliente": base["customer_unique_id"],
        "uf": base["customer_state"],
        "regiao": base["regiao"],
        "cidade": base["customer_city"],
        "data_compra": base["order_purchase_timestamp"].dt.date,
        "data_prevista": base["order_estimated_delivery_date"].dt.date,
        "data_entrega": base["order_delivered_customer_date"].dt.date,
        "receita": base["receita"].round(2),
        "atrasado": base["atrasado"],
        "dias_despacho": base["dias_despacho"],
        "dias_entrega": base["dias_entrega"],
        "primeira_compra": base["primeira_compra"],
        "cliente_voltou": base["cliente_voltou"],
    }
)
fato.to_csv(SAIDA, index=False, sep=";", decimal=",", encoding="utf-8-sig")

recompra = fato[fato["primeira_compra"] == 1].groupby("atrasado")["cliente_voltou"].mean()
print(f"Pedidos: {len(fato):,}")
print(f"Taxa de atraso: {fato['atrasado'].mean():.1%}")
print(f"Receita em pedidos atrasados: R$ {fato.loc[fato['atrasado'] == 1, 'receita'].sum():,.2f}")
print(f"Recompra com atraso na 1a compra: {recompra[1]:.1%} | sem atraso: {recompra[0]:.1%}")
print(f"Arquivo salvo em {SAIDA}")
