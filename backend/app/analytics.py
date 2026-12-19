import pandas as pd
import numpy as np

def profile(df: pd.DataFrame) -> dict:
    cols = []
    for name in df.columns:
        s = df[name]
        cols.append({
            "name": str(name), "dtype": str(s.dtype),
            "missing": int(s.isna().sum()), "unique": int(s.nunique(dropna=True)),
            "sample": [None if pd.isna(x) else str(x) for x in s.dropna().head(3).tolist()]
        })
    numeric = df.select_dtypes(include="number")
    return {
        "rows": int(len(df)), "columns": int(len(df.columns)),
        "duplicate_rows": int(df.duplicated().sum()),
        "missing_cells": int(df.isna().sum().sum()),
        "quality_score": round(100 * (1 - (df.isna().sum().sum() + df.duplicated().sum()) / max(1, df.size)), 1),
        "column_profiles": cols,
        "numeric_summary": numeric.describe().replace({np.nan: None}).to_dict()
    }

def _find_col(df, terms):
    for c in df.columns:
        if any(t in str(c).lower().replace("_", " ") for t in terms):
            return c
    return None

def dashboard(df: pd.DataFrame) -> dict:
    revenue_col = _find_col(df, ["revenue", "sales", "amount", "total"])
    profit_col = _find_col(df, ["profit", "earning"])
    expense_col = _find_col(df, ["expense", "cost"])
    order_col = _find_col(df, ["order id", "order"])
    customer_col = _find_col(df, ["customer"])
    product_col = _find_col(df, ["product", "item"])
    date_col = _find_col(df, ["date", "day", "month"])
    def total(col):
        return round(float(pd.to_numeric(df[col], errors="coerce").fillna(0).sum()), 2) if col else None
    revenue = total(revenue_col)
    profit = total(profit_col)
    expenses = total(expense_col)
    orders = int(df[order_col].nunique()) if order_col else int(len(df))
    customers = int(df[customer_col].nunique()) if customer_col else None
    aov = round(revenue / orders, 2) if revenue is not None and orders else None
    margin = round(profit / revenue * 100, 2) if profit is not None and revenue else None
    monthly = []
    if date_col and revenue_col:
        tmp = df[[date_col, revenue_col]].copy()
        tmp[date_col] = pd.to_datetime(tmp[date_col], errors="coerce")
        tmp[revenue_col] = pd.to_numeric(tmp[revenue_col], errors="coerce")
        tmp = tmp.dropna()
        if not tmp.empty:
            g = tmp.groupby(tmp[date_col].dt.to_period("M"))[revenue_col].sum()
            monthly = [{"month": str(k), "revenue": round(float(v), 2)} for k, v in g.items()]
    by_product = []
    if product_col and revenue_col:
        tmp = df.groupby(product_col)[revenue_col].apply(lambda s: pd.to_numeric(s, errors="coerce").sum()).sort_values(ascending=False).head(10)
        by_product = [{"product": str(k), "revenue": round(float(v), 2)} for k, v in tmp.items()]
    return {
        "revenue": revenue, "profit": profit, "expenses": expenses, "orders": orders,
        "customers": customers, "average_order_value": aov, "profit_margin": margin,
        "monthly_revenue": monthly, "top_products": by_product,
        "detected_columns": {"revenue": str(revenue_col) if revenue_col else None,
          "profit": str(profit_col) if profit_col else None, "expenses": str(expense_col) if expense_col else None,
          "date": str(date_col) if date_col else None, "customer": str(customer_col) if customer_col else None}
    }

def answer_question(df: pd.DataFrame, question: str) -> tuple[str, dict]:
    q = question.lower()
    d = dashboard(df)
    pcol = _find_col(df, ["product", "item"])
    ccol = _find_col(df, ["customer"])
    rcol = _find_col(df, ["revenue", "sales", "amount", "total"])
    if any(x in q for x in ["total revenue", "total sales", "revenue", "sales total"]):
        val = d["revenue"]
        if val is None: return "I couldn't identify a revenue or sales column. Please check the column names.", {"detected_columns": d["detected_columns"]}
        return f"Based on {len(df):,} rows, the total of **{d['detected_columns']['revenue']}** is **{val:,.2f}**.", {"total": val, "column": d["detected_columns"]["revenue"]}
    if ("top" in q or "highest" in q or "best" in q) and pcol and rcol:
        grouped = df.assign(_v=pd.to_numeric(df[rcol], errors="coerce")).groupby(pcol)["_v"].sum().sort_values(ascending=False)
        if grouped.empty: return "There are no valid numeric values to compare.", {}
        name, val = grouped.index[0], float(grouped.iloc[0])
        return f"The highest-performing product by **{rcol}** is **{name}**, with **{val:,.2f}**.", {"product": str(name), "value": val}
    if ("top" in q or "highest" in q) and ccol and rcol:
        grouped = df.assign(_v=pd.to_numeric(df[rcol], errors="coerce")).groupby(ccol)["_v"].sum().sort_values(ascending=False).head(10)
        rows = [{"customer": str(k), "value": round(float(v), 2)} for k, v in grouped.items()]
        return "Here are the top customers by the available sales/revenue column: " + "; ".join(f"{x['customer']}: {x['value']:,.2f}" for x in rows), {"top_customers": rows}
    if "profit" in q:
        if d["profit"] is None: return "I couldn't identify a profit column. Profit cannot be calculated reliably from the available fields.", {}
        return f"Total profit is **{d['profit']:,.2f}**.", {"profit": d["profit"]}
    if "expense" in q or "cost" in q:
        if d["expenses"] is None: return "I couldn't identify an expense or cost column.", {}
        return f"Total expenses/costs in the detected column are **{d['expenses']:,.2f}**.", {"expenses": d["expenses"]}
    if "row" in q or "record" in q or "dataset" in q or "how many" in q:
        return f"This dataset contains **{len(df):,} rows** and **{len(df.columns)} columns**.", {"rows": len(df), "columns": len(df.columns)}
    return ("I can calculate totals, profit, expenses, top products/customers, and dataset size from recognized columns. "
            "Try asking: 'What is my total revenue?' or 'Which product has the highest sales?' "
            "For an accurate answer, ensure your dataset has clearly named columns."), {"available_columns": [str(c) for c in df.columns]}
