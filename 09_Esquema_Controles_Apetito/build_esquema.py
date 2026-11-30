# -*- coding: utf-8 -*-
"""Esquema to be de controles de apetito IA (v3, 30/11/2026).
Uso: python build_esquema.py <ruta_repo> <salida.xlsx>"""
import sys, datetime as dt
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter as L

REPO, OUT = sys.argv[1], sys.argv[2]
IDS = ["BCP-0312", "BCP-0086"]
NI = len(IDS)

rep = pd.read_excel(f"{REPO}/Inputs/Reporte iniciativas IA.xlsx", sheet_name=None)
pbk = pd.read_excel(f"{REPO}/Inputs/Playbook Iniciativas IA (20.11.2026).xlsx", sheet_name="IniciativasVistaActual")
pbk["cod"] = pbk["Código"].astype(str).str.replace(r"\s+", "", regex=True)

F = "Arial"; NAVY = "1F3864"; BLUE = "2E75B6"; GREY = "F2F2F2"; ORANGE = "C55A11"; ORLIGHT = "FBE5D6"
def font(**k): return Font(name=F, size=k.pop("size", 9), **k)
thin = Side(style="thin", color="BFBFBF"); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top"); CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
INFILL = PatternFill("solid", fgColor="FFF2CC"); GFILL = PatternFill("solid", fgColor=GREY)
SEM = {"Verde": "C6EFCE", "Ámbar": "FFEB9C", "Rojo": "FFC7CE", "Sin dato": "E7E6E6"}
SEMF = {"Verde": "006100", "Ámbar": "9C5700", "Rojo": "9C0006", "Sin dato": "595959"}

wb = Workbook()
def sheet(name, tab):
    ws = wb.create_sheet(name); ws.sheet_view.showGridLines = False; ws.sheet_properties.tabColor = tab; ws.sheet_view.zoomScale = 90
    return ws
def title(ws, t, color=NAVY):
    ws["A1"] = t; ws["A1"].font = font(size=14, bold=True, color=color)
def header(ws, row, col, names, fill=NAVY, height=32):
    for i, n in enumerate(names):
        c = ws.cell(row=row, column=col + i, value=n)
        c.font = font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=fill); c.alignment = CENTER; c.border = BOX
    ws.row_dimensions[row].height = height
def put(ws, r, c, v, fmt=None, inp=False, bold=False, wrap=False, color=None, align=None, fill=None):
    cell = ws.cell(row=r, column=c, value=v)
    cell.font = font(bold=bold, color=("0000FF" if inp else (color or "000000"))); cell.border = BOX
    if inp: cell.fill = INFILL
    elif fill: cell.fill = PatternFill("solid", fgColor=fill)
    if fmt: cell.number_format = fmt
    cell.alignment = align or (WRAP if wrap else Alignment(vertical="top"))
    return cell
def section(ws, r, text): ws.cell(row=r, column=1, value=text).font = font(size=11, bold=True, color=NAVY)
def widths(ws, w):
    for i, x in enumerate(w, 1): ws.column_dimensions[L(i)].width = x
def sem_cf(ws, rng):
    first = rng.split(":")[0].replace("$", "")
    for k in SEM:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{first}="{k}"'], fill=PatternFill("solid", fgColor=SEM[k]),
                                                       font=Font(name=F, color=SEMF[k], bold=True)))
def clean(v):
    if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NaT: return None
    if isinstance(v, str):
        v = v.replace("_x000D_", "").replace("&amp;", "&").replace("\xa0", " ").strip(); return v or None
    if isinstance(v, pd.Timestamp): return v.to_pydatetime()
    return v
def todate(v):
    v = clean(v)
    if isinstance(v, str):
        try: return dt.datetime.strptime(v, "%d/%m/%Y")
        except ValueError: return v
    return v
def table(ws, hdr_row, cols, rows, wrapcols=(), h=None):
    header(ws, hdr_row, 1, cols)
    for k, row in enumerate(rows):
        r = hdr_row + 1 + k
        for j, v in enumerate(row):
            v = v if isinstance(v, dt.datetime) else clean(v)
            c = put(ws, r, 1 + j, v, fmt=("dd/mm/yyyy" if isinstance(v, dt.datetime) else None), wrap=(j + 1 in wrapcols))
            if isinstance(v, str) and v.startswith("="): c.fill = GFILL
        if h: ws.row_dimensions[r].height = h
    ws.auto_filter.ref = f"A{hdr_row}:{L(len(cols))}{hdr_row + len(rows)}"
    return hdr_row + len(rows)
order = {c: i for i, c in enumerate(IDS)}

# ---------------- Playbook (una sola base) ----------------
ini = rep["Iniciativas Playbook"]
PB = sheet("Playbook", BLUE); title(PB, "Playbook · iniciativas")
pcols = ["Código", "Nombre Iniciativa", "Descripción Iniciativa", "Estado", "Tipo de solución", "Empresa", "Tipo de Usuarios",
         "Categoría IA", "HerramientaUsuario", "TierAIRiskTeam", "Nombre PO"]
prow = []
for cod in IDS:
    a = ini[ini["Código"] == cod].iloc[0]; b = pbk[pbk.cod == cod].iloc[0]
    prow.append([cod, a["Nombre Iniciativa"], a["Descripción Iniciativa"], a["Estado"], a["Tipo de solución"], b["Empresa"], b["Tipo de Usuarios"],
                 clean(b["Categoría IA"]) or "(vacío)", clean(b["HerramientaUsuario"]) or "(vacío)", clean(b["TierAIRiskTeam"]) or "(vacío)", b["Nombre PO"]])
PB_LAST = table(PB, 3, pcols, prow, wrapcols=(2, 3, 9), h=60)
widths(PB, [11, 26, 42, 13, 18, 10, 13, 13, 30, 11, 20])

# ---------------- Evaluaciones ----------------
ev = rep["Detalle evaluaciones"]; ev = ev[ev["ID IA"].isin(IDS)].copy(); ev["_o"] = ev["ID IA"].map(order); ev = ev.sort_values(["_o", "FechaCreacion"])
E = sheet("Evaluaciones", BLUE); title(E, "Evaluaciones · cuestionarios de evaluación de riesgos")
ecols = ["IDCuestionario", "ID IA", "Equipo evaluador", "NombreIniciativa", "Gestor", "Consultor", "FechaCreacion", "UnidadResponsable", "Estado", "Fecha Inicio", "Fecha Fin"]
erow = [[str(x["IDCuestionario"]), x["ID IA"], x["Equipo evaluador"], x["NombreIniciativa"], x["Gestor"], x["Consultor"], todate(x["FechaCreacion"]),
         x["UnidadResponsable"], x["Estado"], todate(x["Fecha Inicio"]), todate(x["Fecha Fin"])] for _, x in ev.iterrows()]
table(E, 3, ecols, erow, wrapcols=(4,))
widths(E, [13, 11, 12, 30, 20, 20, 11, 26, 11, 11, 11])

# ---------------- Riesgos ----------------
rk = rep["Detalle riesgos"]; rk = rk[rk["ID IA"].isin(IDS)].copy(); rk["_o"] = rk["ID IA"].map(order); rk = rk.sort_values(["_o", "ID Riesgo"])
R = sheet("Riesgos", BLUE); title(R, "Riesgos · riesgos identificados en la evaluación")
rcols = ["ID Riesgo", "IdCuestionario", "ID IA", "Equipo evaluador", "Descripción riesgo", "Taxonomía", "Riesgo residual", "Exposición residual (S/)"]
rrow = [[x["ID Riesgo"], str(x["IdCuestionario"]), x["ID IA"], x["Equipo evaluador"], x["Descripción riesgo"], x["Taxonomía"], x["Riesgo residual"],
         x["Exposición residual"]] for _, x in rk.iterrows()]
R_LAST = table(R, 3, rcols, rrow, wrapcols=(5,), h=45)
for r in range(4, R_LAST + 1): R.cell(row=r, column=8).number_format = "#,##0"
widths(R, [12, 12, 10, 11, 62, 24, 11, 13])

# ---------------- Planes ----------------
pl = rep["Detalle planes"]; pl = pl[pl["ID IA"].isin(IDS)].copy(); pl["_o"] = pl["ID IA"].map(order); pl = pl.sort_values(["_o", "ID Riesgo", "ID Plan"])
P = sheet("Planes", BLUE); title(P, "Planes · planes de acción por riesgo")
pcols2 = ["ID Plan", "IdCuestionario", "ID IA", "ID Riesgo", "Riesgo Residual", "Descripción general del plan", "Responsable del plan de acción",
          "Fecha de fin original", "Fecha de fin actualizado", "Estado de ejecución", "Estado de aprobación"]
prow2 = [[x["ID Plan"], str(x["IdCuestionario"]), x["ID IA"], x["ID Riesgo"], x["Riesgo Residual"], x["Descripción general del plan"],
          x["Responsable del plan de acción"], todate(x["Fecha de fin original"]), todate(x["Fecha de fin actualizado"]),
          x["Estado de ejecución del plan de acción"], x["Estado de aprobación del plan de acción"]] for _, x in pl.iterrows()]
table(P, 3, pcols2, prow2)
widths(P, [13, 12, 10, 12, 10, 55, 24, 11, 11, 11, 11])

# ---------------- Controles ----------------
ct = rep["Detalle controles"]; ct = ct[ct["ID Riesgo"].isin(rk["ID Riesgo"])].copy()
rmap = rk.drop_duplicates("ID Riesgo").set_index("ID Riesgo")
ct["ID IA"] = ct["ID Riesgo"].map(rmap["ID IA"]); ct["_o"] = ct["ID IA"].map(order); ct = ct.sort_values(["_o", "ID Riesgo", "ID Control"])
C = sheet("Controles", BLUE); title(C, "Controles · controles de la evaluación")
ccols = ["ID Control", "ID Riesgo", "Equipo evaluador", "Categoría", "Descripción", "Naturaleza del control", "Tipo de control", "¿Qué mitiga?",
         "ID IA", "Taxonomía del riesgo"]
crow = []
for k, (_, x) in enumerate(ct.iterrows()):
    r = 4 + k
    crow.append([int(x["ID Control"]), x["ID Riesgo"], x["Equipo evaluador"], x["Categoría"], x["Descripción"], x["Naturaleza del control"],
                 x["Tipo de control"], x["¿Qué mitiga?"], f"=VLOOKUP(B{r},Riesgos!$A:$H,3,FALSE)", f"=VLOOKUP(B{r},Riesgos!$A:$H,6,FALSE)"])
C_LAST = table(C, 3, ccols, crow, wrapcols=(5,), h=34)
widths(C, [10, 12, 11, 20, 52, 11, 12, 13, 10, 24])

# ---------------- Apetito ----------------
DIMS = [("RAF-IA-01", "Gobierno de riesgos IA", 0, 3), ("RAF-IA-02", "Legal / Ley IA", 0, 2), ("RAF-IA-03", "Ciber / Privacidad de Datos", 2, 4),
        ("RAF-IA-04", "Operativo y Resiliencia", 2, 4), ("RAF-IA-05", "Terceros", 2, 6), ("RAF-IA-06", "Riesgo de modelo", 2, 4)]
MET = [
    ("GOB-01", "RAF-IA-01", "IA en uso sin registro, dueño o aprobación (Shadow IA)", "0", "—", "≥1"),
    ("GOB-02", "RAF-IA-01", "Brechas críticas abiertas", "0 abiertas", "≥1 en plazo", "≥1 vencida"),
    ("GOB-03", "RAF-IA-01", "Riesgo residual alto o crítico", "Bajo/medio", "Alto", "Crítico"),
    ("GOB-04", "RAF-IA-01", "Cambios materiales sin reevaluación", "0", "—", "≥1"),
    ("LEG-01", "RAF-IA-02", "Incumplimiento legal confirmado", "0", "—", "≥1"),
    ("LEG-02", "RAF-IA-02", "Obligaciones de riesgo alto sin evidencia", "Cumple todas", "—", "Falta ≥1"),
    ("CYB-01", "RAF-IA-03", "Vulnerabilidades AC >30 d por activo IA", "<2%", "2–<5%", "≥5%"),
    ("CYB-02", "RAF-IA-03", "Incidentes significativos con vector IA", "0", "—", "≥1"),
    ("CYB-03", "RAF-IA-03", "Componentes IA obsoletos", "<5%", "5–<10%", "≥10%"),
    ("CYB-04", "RAF-IA-03", "Datos personales sin base legal ni evaluación de privacidad", "Con respaldo", "En trámite con plan", "Sin respaldo"),
    ("OPS-01", "RAF-IA-04", "Pérdidas operativas por eventos IA", "<1,1%", "1,1–<1,3%", "≥1,3%"),
    ("OPS-02", "RAF-IA-04", "Disponibilidad de servicios IA críticos", ">99,5%", "99,0–99,5%", "≤99,0%"),
    ("TER-01", "RAF-IA-05", "Proveedores IA alto riesgo evaluados en 12 m", "100%", "95–<100%", "<95%"),
    ("TER-02", "RAF-IA-05", "Proveedores IA con riesgos AC sin plan", "0", "—", "≥1"),
    ("TER-03", "RAF-IA-05", "Concentración en un proveedor o modelo", "≤2", "3–5", "≥6"),
    ("MRM-01", "RAF-IA-06", "Alucinaciones financieras materiales", "<0,25%", "0,25–<0,50%", "≥0,50%"),
    ("MRM-02", "RAF-IA-06", "Respuestas tóxicas", "<0,20%", "0,20–<0,50%", "≥0,50%"),
    ("MRM-03", "RAF-IA-06", "Fallas ante pruebas adversariales", "<1,0%", "1,0–<2,0%", "≥2,0%"),
    ("MRM-04", "RAF-IA-06", "Deterioro del desempeño vs. validación", "<10%", "10–<15%", "≥15%"),
]
A = sheet("Apetito", "C00000"); title(A, "Apetito · métricas de apetito por iniciativa", "C00000")

# Tabla 2 primero en el diseño (las iniciativas con rojo la leen)
T2 = 6 + NI + 4   # fila de encabezado de la tabla resumen
IC1 = 7           # primera columna de iniciativas en la tabla resumen
ICn = IC1 + NI - 1
CNT = ICn + 1     # n.º de iniciativas en rojo
EST = CNT + 1     # estado de la dimensión
section(A, T2 - 1, "Indicadores de apetito: resultado por iniciativa")
header(A, T2, 1, ["Código", "Indicador", "Verde", "Ámbar", "Rojo", "Cálculo"] + [f"=Playbook!A{4+i}" for i in range(NI)] +
       ["Iniciativas en rojo", "Estado de la dimensión"], height=36)
MROW = {}; DROW = {}
r = T2 + 1
dv = DataValidation(type="list", formula1='"Verde,Ámbar,Rojo,Sin dato"', allow_blank=False); A.add_data_validation(dv)
for code, dname, ap, lim in DIMS:
    DROW[code] = r; mets = [m for m in MET if m[1] == code]
    first, last = r + 1, r + len(mets)
    LIGHT = "DDEBF7"; put(A, r, 1, code, bold=True, fill=LIGHT)
    put(A, r, 2, dname, bold=True, fill=LIGHT); put(A, r, 3, f"≤{ap}" if ap else "0", fill=LIGHT, align=CENTER)
    put(A, r, 4, f"{ap+1}–{lim-1}" if lim - ap > 2 else str(ap + 1), fill=LIGHT, align=CENTER); put(A, r, 5, f"≥{lim}", fill=LIGHT, align=CENTER)
    put(A, r, 6, "Iniciativas con ≥1 métrica en rojo", fill=LIGHT)
    for i in range(NI):
        col = L(IC1 + i); rg = f"{col}{first}:{col}{last}"
        put(A, r, IC1 + i, f'=IF(COUNTIF({rg},"Rojo")>0,"Rojo",IF(COUNTIF({rg},"Ámbar")>0,"Ámbar",IF(COUNTIF({rg},"Verde")={len(mets)},"Verde","Sin dato")))',
            bold=True, align=CENTER)
    put(A, r, CNT, f'=COUNTIF({L(IC1)}{r}:{L(ICn)}{r},"Rojo")', bold=True, align=CENTER, fill=LIGHT)
    put(A, r, EST, f'=IF({L(CNT)}{r}>={lim},"Rojo",IF({L(CNT)}{r}>{ap},"Ámbar","Verde"))', bold=True, align=CENTER)
    A.row_dimensions[r].height = 22
    r += 1
    for m in mets:
        MROW[m[0]] = r
        put(A, r, 1, m[0]); put(A, r, 2, m[2], wrap=True)
        for j in range(3): put(A, r, 3 + j, m[3 + j], align=CENTER)
        put(A, r, 6, "Peor riesgo residual de la iniciativa (Riesgos)" if m[0] == "GOB-03" else "Sin dato en la base", wrap=True,
            color=(None if m[0] == "GOB-03" else "7F7F7F"))
        for i in range(NI):
            if m[0] == "GOB-03":
                hc = f"{L(IC1+i)}${T2}"
                f = (f'=IF(COUNTIFS(Riesgos!$C:$C,{hc},Riesgos!$G:$G,"Crítico")>0,"Rojo",IF(COUNTIFS(Riesgos!$C:$C,{hc},Riesgos!$G:$G,"Alto")>0,"Ámbar",'
                     f'IF(COUNTIFS(Riesgos!$C:$C,{hc})=COUNTIFS(Riesgos!$C:$C,{hc},Riesgos!$G:$G,"Bajo"),"Verde","Sin dato")))')
                put(A, r, IC1 + i, f, align=CENTER, bold=True).fill = GFILL
            else:
                put(A, r, IC1 + i, "Sin dato", inp=True, align=CENTER); dv.add(f"{L(IC1+i)}{r}")
        put(A, r, CNT, f'=COUNTIF({L(IC1)}{r}:{L(ICn)}{r},"Rojo")', align=CENTER)
        put(A, r, EST, None)
        A.row_dimensions[r].height = 26
        r += 1
T2_LAST = r - 1
sem_cf(A, f"{L(IC1)}{T2+1}:{L(ICn)}{T2_LAST}"); sem_cf(A, f"{L(EST)}{T2+1}:{L(EST)}{T2_LAST}")

# Tabla 1: iniciativas con algún rojo
section(A, 3, "Iniciativas con alguna métrica de apetito en rojo")
header(A, 4, 1, ["Código", "Nombre", "Estado", "Métricas en rojo", "Dimensiones en rojo", "Ruta"], height=28)
HL = T2 - 2  # fila auxiliar: orden de las iniciativas con rojo
for i in range(NI):
    col = L(IC1 + i)
    put(A, HL, IC1 + i, f'=IF(COUNTIF({col}{T2+1}:{col}{T2_LAST},"Rojo")>0,MAX(${L(IC1-1)}${HL}:{L(IC1+i-1)}{HL})+1,"")', color="FFFFFF")
    A.cell(row=HL, column=IC1 + i).border = Border()
A.cell(row=HL, column=IC1 - 1, value=0).font = font(color="FFFFFF")
hdr = f"${L(IC1)}${T2}:${L(ICn)}${T2}"; hl = f"${L(IC1)}${HL}:${L(ICn)}${HL}"
for k in range(NI):
    rr = 5 + k
    put(A, rr, 1, f'=IFERROR(INDEX({hdr},MATCH({k+1},{hl},0)),"")', bold=True)
    put(A, rr, 2, f'=IF(A{rr}="","",VLOOKUP(A{rr},Playbook!$A:$K,2,FALSE))', wrap=True)
    put(A, rr, 3, f'=IF(A{rr}="","",VLOOKUP(A{rr},Playbook!$A:$K,4,FALSE))')
    colsel = f"MATCH(A{rr},{hdr},0)"
    put(A, rr, 4, f'=IF(A{rr}="","",COUNTIFS($A${T2+1}:$A${T2_LAST},"<>RAF-IA*",INDEX(${L(IC1)}${T2+1}:${L(ICn)}${T2_LAST},0,{colsel}),"Rojo"))', align=CENTER, bold=True)
    dims = "&".join(f'IF(INDEX(${L(IC1)}${DROW[d[0]]}:${L(ICn)}${DROW[d[0]]},1,{colsel})="Rojo","{d[1]}  ","")' for d in DIMS)
    put(A, rr, 5, f'=IF(A{rr}="","",TRIM({dims}))', wrap=True)
    put(A, rr, 6, f'=IF(A{rr}="","","Ruta del apetito: decide Comité RNF o CAR según el cupo de la dimensión")', wrap=True)
    A.row_dimensions[rr].height = 30
A.conditional_formatting.add(f"A5:F{4+NI}", FormulaRule(formula=['$A5<>""'], fill=PatternFill("solid", fgColor=SEM["Rojo"])))
widths(A, [10, 40, 12, 12, 12, 24] + [12] * NI + [11, 13])

# ---------------- Tablón general ----------------
T = sheet("Tablon_General", "00B050"); title(T, "Tablón general · controles por dimensión", "00B050")
for rng, txt, fill in [("A3:I3", "Iniciativa", BLUE), ("J3:P3", "Control", BLUE), ("Q3:V3", "Dimensiones", ORANGE)]:
    T.merge_cells(rng); c = T[rng.split(":")[0]]; c.value = txt; c.font = font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=fill); c.alignment = CENTER
th = ["Código", "Nombre iniciativa", "Estado", "TierAIRiskTeam", "Categoría IA", "Tipo de Usuarios", "Tipo de solución", "Empresa", "HerramientaUsuario",
      "ID control", "Origen", "Control", "¿Métrica de apetito?", "Equipo evaluador", "Taxonomía del riesgo", "Dimensión"] + [d[1] for d in DIMS]
header(T, 4, 1, th, height=48)
for j in range(17, 23): T.cell(row=4, column=j).fill = PatternFill("solid", fgColor=ORANGE)
keys = []
for cod in IDS:
    for m in MET: keys.append((cod, m[0], "Apetito"))
    for _, x in ct[ct["ID IA"] == cod].iterrows(): keys.append((cod, int(x["ID Control"]), "RNF"))
AT = f"Apetito!$A${T2+1}:$B${T2_LAST}"
for k, (cod, key, orig) in enumerate(keys):
    r = 5 + k
    put(T, r, 1, cod, bold=True); put(T, r, 10, key); put(T, r, 11, orig, align=CENTER)
    for c, n in [(2, 2), (3, 4), (4, 10), (5, 8), (6, 7), (7, 5), (8, 6), (9, 9)]:
        put(T, r, c, f"=VLOOKUP($A{r},Playbook!$A:$K,{n},FALSE)", wrap=(c in (2, 9)))
    put(T, r, 12, f'=IF($K{r}="Apetito",VLOOKUP($J{r},{AT},2,FALSE),VLOOKUP($J{r},Controles!$A:$J,5,FALSE))', wrap=True)
    put(T, r, 13, f'=IF($K{r}="Apetito","Sí","No")', align=CENTER, bold=True)
    put(T, r, 14, f'=IF($K{r}="Apetito","",VLOOKUP($J{r},Controles!$A:$J,3,FALSE))')
    put(T, r, 15, f'=IF($K{r}="Apetito","",VLOOKUP($J{r},Controles!$A:$J,10,FALSE))')
    names = "{" + ",".join(f'"{d[1]}"' for d in DIMS) + "}"
    put(T, r, 16, f'=IF($K{r}="Apetito",INDEX({names},MATCH(LEFT($J{r},3),{{"GOB","LEG","CYB","OPS","TER","MRM"}},0)),"Sin asignar")', wrap=True)
    sem = f"INDEX(Apetito!${L(IC1)}${T2+1}:${L(ICn)}${T2_LAST},MATCH($J{r},Apetito!$A${T2+1}:$A${T2_LAST},0),MATCH($A{r},Apetito!${L(IC1)}${T2}:${L(ICn)}${T2},0))"
    for i, d in enumerate(DIMS):
        put(T, r, 17 + i, f'=IF($P{r}={L(17+i)}$4,{sem},"")', align=CENTER, bold=True)
    T.row_dimensions[r].height = 30
T_LAST = 4 + len(keys)
sem_cf(T, f"Q5:V{T_LAST}")
T.conditional_formatting.add(f"M5:M{T_LAST}", FormulaRule(formula=['$M5="Sí"'], fill=PatternFill("solid", fgColor=ORLIGHT), font=Font(name=F, bold=True, color=ORANGE)))
T.conditional_formatting.add(f"A5:V{T_LAST}", FormulaRule(formula=['$A5<>$A4'], border=Border(top=Side(style="medium", color=NAVY))))
T.auto_filter.ref = f"A4:V{T_LAST}"
widths(T, [10, 24, 12, 9, 12, 12, 15, 9, 22, 10, 9, 40, 9, 12, 20, 16, 11, 11, 11, 11, 11, 11])

# ---------------- Modelo ER ----------------
ER = sheet("Modelo_ER", NAVY); title(ER, "Modelo entidad-relación")
def erbox(r, c, name, fields, w=2):
    ER.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c + w - 1)
    h = ER.cell(row=r, column=c, value=name); h.font = font(bold=True, color="FFFFFF"); h.fill = PatternFill("solid", fgColor=NAVY); h.alignment = CENTER
    for i, f in enumerate(fields):
        ER.merge_cells(start_row=r + 1 + i, start_column=c, end_row=r + 1 + i, end_column=c + w - 1)
        cell = ER.cell(row=r + 1 + i, column=c, value=f); cell.font = font(bold=f.startswith(("PK", "FK")))
    for rr in range(r, r + 1 + len(fields)):
        for cc in range(c, c + w):
            ER.cell(row=rr, column=cc).border = Border(left=Side(style="medium", color=NAVY) if cc == c else None,
                                                      right=Side(style="medium", color=NAVY) if cc == c + w - 1 else None,
                                                      top=Side(style="medium", color=NAVY) if rr == r else None,
                                                      bottom=Side(style="medium", color=NAVY) if rr == r + len(fields) else None)
def link(r, c, txt):
    cell = ER.cell(row=r, column=c, value=txt); cell.font = font(bold=True, color=NAVY, size=8); cell.alignment = CENTER
erbox(3, 1, "Playbook", ["PK  Código", "Nombre Iniciativa", "Estado", "Tipo de solución", "Empresa", "Tipo de Usuarios", "Categoría IA", "HerramientaUsuario", "TierAIRiskTeam"])
link(4, 3, "1 : N\n─────▶\nCódigo = ID IA")
erbox(3, 4, "Evaluaciones", ["PK  IDCuestionario", "FK  ID IA", "Equipo evaluador", "Estado", "Fecha Inicio / Fin"])
link(4, 6, "1 : N\n─────▶\nIDCuestionario")
erbox(3, 7, "Riesgos", ["PK  ID Riesgo", "FK  IdCuestionario", "FK  ID IA", "Descripción riesgo", "Taxonomía", "Riesgo residual"])
link(4, 9, "1 : N\n─────▶\nID Riesgo")
erbox(3, 10, "Controles", ["PK  ID Control", "FK  ID Riesgo", "Equipo evaluador", "Categoría", "Descripción", "Tipo de control"])
link(11, 8, "1 : N  ▼\nIdCuestionario + ID Riesgo")
erbox(13, 7, "Planes", ["PK  ID Plan", "FK  IdCuestionario + ID Riesgo", "FK  ID IA", "Fechas de fin", "Estado de ejecución"])
ER.row_dimensions[4].height = 36; ER.row_dimensions[11].height = 28
header(ER, 21, 1, ["Tabla 1", "Campo", "Tabla 2", "Campo", "Relación", "Cobertura hoy", "", "", "Observación", "", "", ""], height=24)
ER.merge_cells("F21:H21"); ER.merge_cells("I21:L21")
RELS = [("Playbook", "Código", "Evaluaciones", "ID IA", "1 : N", "162 de 162 evaluaciones; 150 iniciativas evaluadas", "Una iniciativa puede tener varias evaluaciones"),
        ("Evaluaciones", "IDCuestionario", "Riesgos", "IdCuestionario", "1 : N", "167 de 167 riesgos", "Riesgos también trae ID IA"),
        ("Riesgos", "ID Riesgo", "Controles", "ID Riesgo", "1 : N", "208 de 208 controles", "9 riesgos se repiten en más de 1 iniciativa (16 controles ambiguos)"),
        ("Riesgos", "IdCuestionario + ID Riesgo", "Planes", "IdCuestionario + ID Riesgo", "1 : N", "173 de 173 filas", "Llave doble")]
for i, rl in enumerate(RELS):
    rr = 22 + i
    for j, v in enumerate(rl[:5]): put(ER, rr, 1 + j, v, wrap=True)
    put(ER, rr, 6, rl[5], wrap=True); ER.merge_cells(f"F{rr}:H{rr}")
    put(ER, rr, 9, rl[6], wrap=True); ER.merge_cells(f"I{rr}:L{rr}")
    ER.row_dimensions[rr].height = 28
widths(ER, [15, 15, 13, 15, 15, 13, 15, 15, 13, 15, 15, 13])

# ---------------- Recomendaciones ----------------
RC = sheet("Recomendaciones", "FFC000"); title(RC, "Recomendaciones")
header(RC, 3, 1, ["#", "Recomendación", "Base", "Campo nuevo", "Para qué"])
RECS = [("Identificar si el control es una métrica de apetito", "Controles", "¿Métrica de apetito? (Sí/No) + Código de métrica (GOB-01…MRM-04)", "Separar los controles de apetito y llevarlos a la hoja Apetito"),
        ("Diferenciar los riesgos de disciplina IA", "Riesgos", "Disciplina IA (Sí/No) + Categoría IA (11 categorías)", "Separar los riesgos de IA de los RNF generales"),
        ("Registrar el semáforo de cada control", "Controles", "Semáforo (Verde/Ámbar/Rojo)", "Calcular las métricas de apetito por iniciativa"),
        ("Asignar la dimensión al control", "Controles", "Dimensión (RAF-IA-01…06)", "Ubicar cada control en su dimensión del tablón"),
        ("Unir el control con su iniciativa", "Controles", "ID IA + IdCuestionario", "Evitar controles ambiguos por riesgos repetidos")]
for i, rc in enumerate(RECS):
    rr = 4 + i
    put(RC, rr, 1, i + 1, align=CENTER)
    for j, v in enumerate(rc): put(RC, rr, 2 + j, v, wrap=True, bold=(j == 0))
    RC.row_dimensions[rr].height = 34
widths(RC, [4, 36, 12, 44, 44])

# ---------------- Inicio ----------------
S = wb["Sheet"]; S.title = "Inicio"; S.sheet_view.showGridLines = False; S.sheet_properties.tabColor = NAVY
title(S, "Esquema to be · controles de apetito de riesgo IA")
def box(r, c, txt, fill, fc="FFFFFF"):
    S.merge_cells(start_row=r, start_column=c, end_row=r + 1, end_column=c + 1)
    cell = S.cell(row=r, column=c, value=txt); cell.fill = PatternFill("solid", fgColor=fill); cell.font = font(bold=True, color=fc, size=10); cell.alignment = CENTER
def arr(r, c):
    cell = S.cell(row=r, column=c, value="▶"); cell.font = font(size=14, bold=True, color=NAVY); cell.alignment = CENTER
box(3, 1, "Bases\nPlaybook · Evaluaciones\nRiesgos · Planes · Controles", BLUE); arr(3, 3)
box(3, 4, "Tablón general\ncontrol × dimensión", "00B050"); arr(3, 6)
box(3, 7, "Apetito\niniciativas con rojo", "C00000")
for rr in (3, 4): S.row_dimensions[rr].height = 26
header(S, 7, 1, ["Hoja", "", "Para qué"], height=22); S.merge_cells("A7:B7"); S.merge_cells("C7:H7")
HOJAS = [("Modelo_ER", "Cómo se unen las bases"), ("Playbook", "Datos de la iniciativa"), ("Evaluaciones", "Cuestionarios de evaluación"),
         ("Riesgos", "Riesgos de la evaluación"), ("Planes", "Planes de acción"), ("Controles", "Controles de la evaluación"),
         ("Tablon_General", "Controles por dimensión con su semáforo"), ("Apetito", "Iniciativas con rojo e indicadores de apetito"),
         ("Recomendaciones", "Campos a agregar en las bases")]
for i, (h, d) in enumerate(HOJAS):
    rr = 8 + i
    c = put(S, rr, 1, h, bold=True); c.hyperlink = f"#'{h}'!A1"; c.font = font(bold=True, color="0563C1", underline="single"); S.merge_cells(f"A{rr}:B{rr}")
    put(S, rr, 3, d); S.merge_cells(f"C{rr}:H{rr}")
widths(S, [14, 12, 6, 14, 12, 6, 14, 12])

wb._sheets = [wb[n] for n in ["Inicio", "Modelo_ER", "Playbook", "Evaluaciones", "Riesgos", "Planes", "Controles", "Tablon_General", "Apetito", "Recomendaciones"]]
wb.active = 0
wb.save(OUT)
print("ok", len(keys))
