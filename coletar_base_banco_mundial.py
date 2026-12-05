"""Coleta a base do Projeto Final a partir da API pública de projetos do Banco Mundial.

Gera `projetos_banco_mundial_ieg.csv`: um projeto encerrado por linha, com os atributos
conhecidos na aprovação e a avaliação ex post do IEG (Independent Evaluation Group).

Uso:  python coletar_base_banco_mundial.py
Fonte: https://search.worldbank.org/api/v2/projects (dados abertos, CC BY 4.0)
"""
import json
import time
import urllib.request
from pathlib import Path

import csv

API = "https://search.worldbank.org/api/v2/projects"
CAMPOS = [
    "id", "project_name", "regionname", "countryshortname", "countrycode",
    "lendinginstr", "lendinginstrtype", "prodline", "projectfinancialtype",
    "boardapprovaldate", "approvalfy", "closingdate",
    "totalamt", "totalcommamt", "idacommamt", "ibrdcommamt", "grantamt", "lendprojectcost",
    "envassesmentcategorycode", "sector1", "sector2", "sector3", "mjsector_namecode",
    "theme_level1data", "pdo", "borrower", "impagency",
    "outcome", "evaltype", "evaldate", "icrquality", "mequality",
    "bankqualityatentry", "bankqualityofsupervision", "overallbankperf",
]
LINHAS_POR_PAGINA = 500
SAIDA = Path(__file__).with_name("projetos_banco_mundial_ieg.csv")


def baixar(offset: int) -> dict:
    url = (f"{API}?format=json&status_exact=Closed&rows={LINHAS_POR_PAGINA}&os={offset}"
           f"&fl={','.join(CAMPOS)}")
    for tentativa in range(5):
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                return json.load(r)
        except Exception as erro:  # rede instável: tenta de novo com espera crescente
            print(f"  falha em os={offset} ({erro}); nova tentativa")
            time.sleep(5 * (tentativa + 1))
    raise RuntimeError(f"não foi possível baixar os={offset}")


def primeiro(valor):
    """A API devolve alguns campos como lista repetida; fica o primeiro elemento."""
    if isinstance(valor, list):
        return valor[0] if valor else None
    return valor


def numero(valor):
    if valor in (None, ""):
        return None
    return float(str(valor).replace(",", ""))


def achatar(p: dict) -> dict:
    s1 = p.get("sector1") or {}
    mj = p.get("mjsector_namecode") or []
    temas = p.get("theme_level1data") or []
    return {
        "id": p.get("id"),
        "nome_projeto": p.get("project_name"),
        "regiao": p.get("regionname"),
        "pais": p.get("countryshortname"),
        "instrumento": p.get("lendinginstr"),
        "linha_produto": p.get("prodline"),
        "tipo_financiamento": ";".join(p.get("projectfinancialtype") or []),
        "data_aprovacao": (p.get("boardapprovaldate") or "")[:10],
        "ano_fiscal_aprovacao": p.get("approvalfy"),
        "data_encerramento_efetiva": p.get("closingdate"),
        "valor_total_usd": numero(p.get("totalamt")),
        "compromisso_total_usd": numero(p.get("totalcommamt")),
        "compromisso_ida_usd": numero(p.get("idacommamt")),
        "compromisso_ibrd_usd": numero(p.get("ibrdcommamt")),
        "doacao_usd": numero(p.get("grantamt")),
        "custo_total_projeto_usd": numero(p.get("lendprojectcost")),
        "categoria_ambiental": p.get("envassesmentcategorycode"),
        "setor_principal": s1.get("Name") if isinstance(s1, dict) else None,
        "setor_principal_pct": s1.get("Percent") if isinstance(s1, dict) else None,
        "n_setores": sum(1 for k in ("sector1", "sector2", "sector3")
                         if isinstance(p.get(k), dict) and p[k].get("Name")),
        "macrossetor": mj[0]["name"] if mj and isinstance(mj[0], dict) else None,
        "n_temas": len(temas),
        "objetivo_pdo": (primeiro(p.get("pdo")) or "").strip(),
        "mutuario": p.get("borrower"),
        "agencia_implementadora": p.get("impagency"),
        # --- avaliação ex post (IEG): só existe DEPOIS do encerramento ---
        "ieg_desfecho": primeiro(p.get("outcome")),
        "ieg_tipo_avaliacao": primeiro(p.get("evaltype")),
        "ieg_data_avaliacao": (primeiro(p.get("evaldate")) or "")[:10],
        "ieg_qualidade_icr": primeiro(p.get("icrquality")),
        "ieg_qualidade_me": primeiro(p.get("mequality")),
        "ieg_banco_qualidade_entrada": primeiro(p.get("bankqualityatentry")),
        "ieg_banco_supervisao": primeiro(p.get("bankqualityofsupervision")),
        "ieg_banco_desempenho": primeiro(p.get("overallbankperf")),
    }


def main():
    total = int(baixar(0)["total"])
    print(f"{total} projetos encerrados na API")
    linhas = []
    for offset in range(0, total, LINHAS_POR_PAGINA):
        dados = baixar(offset)
        linhas += [achatar(p) for p in dados["projects"].values()]
        print(f"  {len(linhas)}/{total}")
        time.sleep(0.5)
    vistos, unicas = set(), []
    for linha in linhas:
        if linha["id"] not in vistos:
            vistos.add(linha["id"])
            unicas.append(linha)
    avaliadas = [l for l in unicas if l["ieg_desfecho"]]
    avaliadas.sort(key=lambda l: l["id"])
    with SAIDA.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(avaliadas[0].keys()))
        w.writeheader()
        w.writerows(avaliadas)
    print(f"{len(unicas)} projetos únicos; {len(avaliadas)} com avaliação do IEG -> {SAIDA}")


if __name__ == "__main__":
    main()
