# -*- coding: utf-8 -*-
"""Esquema to be de controles de apetito IA (v2, 30/11/2026).
Solo campos existentes de Reporte iniciativas IA y Playbook 20.11; lo nuevo se marca como 'to be'.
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

rep = pd.read_excel(f"{REPO}/Inputs/Reporte iniciativas IA.xlsx", sheet_name=None)
pbk = pd.read_excel(f"{REPO}/Inputs/Playbook Iniciativas IA (20.11.2026).xlsx", sheet_name="IniciativasVistaActual")
pbk["cod"] = pbk["Código"].astype(str).str.replace(r"\s+", "", regex=True)

# ---------- estilos ----------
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
def title(ws, t, sub, tobe=False):
    ws["A1"] = t; ws["A1"].font = font(size=14, bold=True, color=ORANGE if tobe else NAVY)
    ws["A2"] = sub; ws["A2"].font = font(italic=True, color="595959")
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
def note(ws, r, c, text, span=8, h=None):
    cell = ws.cell(row=r, column=c, value=text); cell.font = font(italic=True, color="595959"); cell.alignment = WRAP
    ws.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c + span - 1)
    if h: ws.row_dimensions[r].height = h
def widths(ws, w):
    for i, x in enumerate(w, 1): ws.column_dimensions[L(i)].width = x
def sem_cf(ws, rng):
    first = rng.split(":")[0].replace("$", "")
    for k in SEM:
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{first}="{k}"'], fill=PatternFill("solid", fgColor=SEM[k]),
                                                       font=Font(name=F, color=SEMF[k], bold=True)))
def colrow(ws, row, col, labels):  # fila de "n.º de columna" para que se lean los BUSCARV
    for i, s in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=s); c.font = font(size=8, color="7F7F7F"); c.alignment = CENTER
def clean(v):
    if v is None or (isinstance(v, float) and pd.isna(v)) or v is pd.NaT: return None
    if isinstance(v, str):
        v = v.replace("_x000D_", "").replace("&amp;", "&").strip(); return v or None
    if isinstance(v, pd.Timestamp): return v.to_pydatetime()
    return v
def todate(v):
    v = clean(v)
    if isinstance(v, str):
        try: return dt.datetime.strptime(v, "%d/%m/%Y")
        except ValueError: return v
    return v
def table(ws, hdr_row, cols, rows, src, tobe_cols=()):
    """Escribe una tabla: fila de n.º de columna, encabezado y datos."""
    colrow(ws, hdr_row - 1, 1, [f"col {i+1}" for i in range(len(cols))])
    header(ws, hdr_row, 1, cols)
    for j in tobe_cols: ws.cell(row=hdr_row, column=j).fill = PatternFill("solid", fgColor=ORANGE)
    for k, row in enumerate(rows):
        for j, v in enumerate(row):
            v = clean(v) if not isinstance(v, dt.datetime) else v
            isf = isinstance(v, str) and v.startswith("=")
            c = put(ws, hdr_row + 1 + k, 1 + j, v, fmt=("dd/mm/yyyy" if isinstance(v, dt.datetime) else None))
            if isf: c.fill = GFILL
    ws.freeze_panes = ws.cell(row=hdr_row + 1, column=2)
    return hdr_row + len(rows)

# =====================================================================
# 1. Fuentes como módulos (solo campos existentes)
# =====================================================================
order = {c: i for i, c in enumerate(IDS)}

# BD_Playbook
PB = sheet("BD_Playbook", BLUE)
title(PB, "BD_Playbook · inventario de iniciativas (as is)", "Fuente: Playbook Iniciativas IA (20.11.2026) › IniciativasVistaActual. Solo las 2 iniciativas del ejemplo. Col 1 limpia el código (quita saltos de línea) para poder unir.")
pcols = ["Código limpio", "Código (original)", "Nombre de la iniciativa", "Empresa", "Tipo de Usuarios", "Categoría IA", "HerramientaUsuario", "TierAIRiskTeam", "Nombre PO", "EstadoRegistroValor"]
prow = []
for k, cod in enumerate(IDS):
    b = pbk[pbk.cod == cod].iloc[0]; r = 5 + k
    prow.append([f"=TRIM(CLEAN(B{r}))", b["Código"], b["Nombre de la iniciativa"], b["Empresa"], b["Tipo de Usuarios"], b["Categoría IA"],
                 b["HerramientaUsuario"], b["TierAIRiskTeam"], b["Nombre PO"], b["EstadoRegistroValor"]])
PB_LAST = table(PB, 4, pcols, prow, "Playbook")
for r in range(5, PB_LAST + 1): PB.cell(row=r, column=2).alignment = Alignment(wrap_text=False, vertical="top")
widths(PB, [12, 12, 30, 10, 14, 14, 40, 11, 20, 14])

# BD_Iniciativas (Reporte + campos traídos del Playbook con BUSCARV)
ini = rep["Iniciativas Playbook"]
I = sheet("BD_Iniciativas", BLUE)
title(I, "BD_Iniciativas · ficha de la iniciativa (as is)", "Col 1–5: Reporte iniciativas IA › Iniciativas Playbook. Col 6–11: se traen de BD_Playbook con BUSCARV por el código.")
icols = ["Código", "Nombre Iniciativa", "Descripción Iniciativa", "Estado", "Tipo de solución",
         "Empresa", "Tipo de Usuarios", "Categoría IA", "HerramientaUsuario", "TierAIRiskTeam", "Nombre PO"]
def vpb(r, n): return f'=IF(VLOOKUP($A{r},BD_Playbook!$A:$J,{n},FALSE)="","(vacío)",VLOOKUP($A{r},BD_Playbook!$A:$J,{n},FALSE))'
irow = []
for k, cod in enumerate(IDS):
    a = ini[ini["Código"] == cod].iloc[0]; r = 5 + k
    irow.append([cod, a["Nombre Iniciativa"], a["Descripción Iniciativa"], a["Estado"], a["Tipo de solución"],
                 vpb(r, 4), vpb(r, 5), vpb(r, 6), vpb(r, 7), vpb(r, 8), vpb(r, 9)])
I_LAST = table(I, 4, icols, irow, "Reporte")
for r in range(5, I_LAST + 1):
    I.row_dimensions[r].height = 60; I.cell(row=r, column=3).alignment = WRAP; I.cell(row=r, column=9).alignment = WRAP
widths(I, [11, 26, 42, 13, 18, 10, 13, 13, 30, 11, 20])

# BD_Evaluaciones
ev = rep["Detalle evaluaciones"]; ev = ev[ev["ID IA"].isin(IDS)].copy()
ev["_o"] = ev["ID IA"].map(order); ev = ev.sort_values(["_o", "FechaCreacion"])
E = sheet("BD_Evaluaciones", BLUE)
title(E, "BD_Evaluaciones · cuestionarios de evaluación (as is)", "Fuente: Reporte iniciativas IA › Detalle evaluaciones. Llave: IDCuestionario. Se une a la iniciativa por ID IA.")
ecols = ["IDCuestionario", "ID IA", "Equipo evaluador", "NombreIniciativa", "Gestor", "Consultor", "FechaCreacion", "UnidadResponsable", "Estado", "Fecha Inicio", "Fecha Fin"]
erow = [[str(x["IDCuestionario"]), x["ID IA"], x["Equipo evaluador"], x["NombreIniciativa"], x["Gestor"], x["Consultor"], todate(x["FechaCreacion"]),
         x["UnidadResponsable"], x["Estado"], todate(x["Fecha Inicio"]), todate(x["Fecha Fin"])] for _, x in ev.iterrows()]
E_LAST = table(E, 4, ecols, erow, "Reporte")
note(E, E_LAST + 2, 1, "Se omite la columna 'Descripcion' (texto largo) para facilitar la lectura; está en la base original.", 8)
widths(E, [13, 11, 12, 30, 20, 20, 11, 26, 11, 11, 11])

# BD_Riesgos
rk = rep["Detalle riesgos"]; rk = rk[rk["ID IA"].isin(IDS)].copy()
rk["_o"] = rk["ID IA"].map(order); rk = rk.sort_values(["_o", "ID Riesgo"])
R = sheet("BD_Riesgos", BLUE)
title(R, "BD_Riesgos · riesgos de la evaluación (as is)", "Fuente: Reporte iniciativas IA › Detalle riesgos. Col 1 = ID Riesgo para que los controles lo busquen con BUSCARV. Col 10 trae el estado de la evaluación por IdCuestionario.")
rcols = ["ID Riesgo", "IdCuestionario", "ID IA", "Equipo evaluador", "Nombre Iniciativa", "Descripción riesgo", "Taxonomía", "Riesgo residual", "Exposición residual (S/)", "Estado de la evaluación"]
rrow = []
for k, (_, x) in enumerate(rk.iterrows()):
    r = 5 + k
    rrow.append([x["ID Riesgo"], str(x["IdCuestionario"]), x["ID IA"], x["Equipo evaluador"], x["Nombre Iniciativa"], x["Descripción riesgo"],
                 x["Taxonomía"], x["Riesgo residual"], x["Exposición residual"], f"=VLOOKUP(B{r},BD_Evaluaciones!$A:$K,9,FALSE)"])
R_LAST = table(R, 4, rcols, rrow, "Reporte")
for r in range(5, R_LAST + 1):
    R.cell(row=r, column=6).alignment = WRAP; R.cell(row=r, column=9).number_format = "#,##0"; R.row_dimensions[r].height = 45
widths(R, [12, 12, 10, 11, 24, 60, 22, 10, 12, 12])

# BD_Planes
pl = rep["Detalle planes"]; pl = pl[pl["ID IA"].isin(IDS)].copy()
pl["_o"] = pl["ID IA"].map(order); pl = pl.sort_values(["_o", "ID Riesgo", "ID Plan"])
P = sheet("BD_Planes", BLUE)
title(P, "BD_Planes · planes de acción (as is)", "Fuente: Reporte iniciativas IA › Detalle planes. 1 fila = plan × riesgo. Se une al riesgo por IdCuestionario + ID Riesgo.")
pcols2 = ["ID Plan", "IdCuestionario", "ID IA", "ID Riesgo", "Riesgo Residual", "Descripción general del plan", "Responsable del plan de acción",
          "Fecha de fin original", "Fecha de fin actualizado", "Estado de ejecución", "Estado de aprobación"]
prow2 = [[x["ID Plan"], str(x["IdCuestionario"]), x["ID IA"], x["ID Riesgo"], x["Riesgo Residual"], x["Descripción general del plan"],
          x["Responsable del plan de acción"], todate(x["Fecha de fin original"]), todate(x["Fecha de fin actualizado"]),
          x["Estado de ejecución del plan de acción"], x["Estado de aprobación del plan de acción"]] for _, x in pl.iterrows()]
P_LAST = table(P, 4, pcols2, prow2, "Reporte")
widths(P, [13, 12, 10, 12, 10, 55, 24, 11, 11, 11, 11])

# BD_Controles
ct = rep["Detalle controles"]; ct = ct[ct["ID Riesgo"].isin(rk["ID Riesgo"])].copy()
rmap = rk.drop_duplicates("ID Riesgo").set_index("ID Riesgo")
ct["ID IA"] = ct["ID Riesgo"].map(rmap["ID IA"]); ct["_o"] = ct["ID IA"].map(order)
ct = ct.sort_values(["_o", "ID Riesgo", "ID Control"])
C = sheet("BD_Controles", BLUE)
title(C, "BD_Controles · controles de la evaluación (as is)", "Fuente: Reporte iniciativas IA › Detalle controles (col 1–8). La base no trae ID IA: col 9–11 se traen de BD_Riesgos con BUSCARV por ID Riesgo.")
ccols = ["ID Control", "ID Riesgo", "Equipo evaluador", "Categoría", "Descripción", "Naturaleza del control", "Tipo de control", "¿Qué mitiga?",
         "ID IA", "Taxonomía del riesgo", "Riesgo residual"]
crow = []
for k, (_, x) in enumerate(ct.iterrows()):
    r = 5 + k
    crow.append([int(x["ID Control"]), x["ID Riesgo"], x["Equipo evaluador"], x["Categoría"], x["Descripción"], x["Naturaleza del control"],
                 x["Tipo de control"], x["¿Qué mitiga?"], f"=VLOOKUP(B{r},BD_Riesgos!$A:$J,3,FALSE)",
                 f"=VLOOKUP(B{r},BD_Riesgos!$A:$J,7,FALSE)", f"=VLOOKUP(B{r},BD_Riesgos!$A:$J,8,FALSE)"])
C_LAST = table(C, 4, ccols, crow, "Reporte")
for r in range(5, C_LAST + 1): C.cell(row=r, column=5).alignment = WRAP; C.row_dimensions[r].height = 34
note(C, C_LAST + 2, 1, "Hoy no existen en esta tabla: resultado o semáforo del control, dimensión, tipo IA/RNF ni marca de métrica de apetito (ver Recomendaciones).", 9)
widths(C, [10, 12, 11, 20, 50, 11, 12, 13, 10, 22, 10])

# =====================================================================
# 2. To be: catálogo y métricas de apetito por iniciativa
# =====================================================================
DIMS = [("RAF-IA-01", "Gobierno de riesgos IA", 0, "1–2", 3, "AI Risk Officer"), ("RAF-IA-02", "Legal / Ley IA", 0, "1", 2, "Legal"),
        ("RAF-IA-03", "Ciber / Privacidad de Datos", 2, "3", 4, "Ciberseguridad"), ("RAF-IA-04", "Operativo y Resiliencia", 2, "3", 4, "RNF"),
        ("RAF-IA-05", "Terceros", 2, "3–5", 6, "Terceros"), ("RAF-IA-06", "Riesgo de modelo", 2, "3", 4, "MRM")]
MET = [
    ("GOB-01", "RAF-IA-01", "IA en uso sin registro, dueño o aprobación (Shadow IA)", "Propio IA", "0", "—", "≥1", "Conteo; cruce del registro con fuentes independientes"),
    ("GOB-02", "RAF-IA-01", "Brechas críticas abiertas", "Propio IA", "0 abiertas", "≥1 en plazo", "≥1 vencida", "Estado; 'brecha crítica' por validar con AI Risk Team"),
    ("GOB-03", "RAF-IA-01", "Riesgo residual alto o crítico", "Propio IA", "Bajo/medio", "Alto", "Crítico", "De la evaluación RNF; consolida el AI Risk Officer"),
    ("GOB-04", "RAF-IA-01", "Cambios materiales sin reevaluación", "Propio IA", "0", "—", "≥1", "Conteo de cambios"),
    ("LEG-01", "RAF-IA-02", "Incumplimiento legal confirmado", "Propio IA", "0", "—", "≥1", "Confirmado por Legal"),
    ("LEG-02", "RAF-IA-02", "Obligaciones de riesgo alto sin evidencia", "Propio IA", "Cumple todas", "—", "Falta ≥1", "Transparencia, supervisión humana, registro/documentación"),
    ("CYB-01", "RAF-IA-03", "Vulnerabilidades AC >30 d por activo IA", "Heredado (vig. 20)", "<2%", "2–<5%", "≥5%", "Vulnerabilidades AC >30 d ÷ activos IA"),
    ("CYB-02", "RAF-IA-03", "Incidentes significativos con vector IA", "Heredado (vig. 21)", "0", "—", "≥1", "Conteo"),
    ("CYB-03", "RAF-IA-03", "Componentes IA obsoletos", "Heredado (vig. 19)", "<5%", "5–<10%", "≥10%", "Instancias obsoletas ÷ instancias IA"),
    ("CYB-04", "RAF-IA-03", "Datos personales sin base legal ni evaluación de privacidad", "Propio IA", "Con respaldo", "En trámite con plan", "Sin respaldo", "Estado"),
    ("OPS-01", "RAF-IA-04", "Pérdidas operativas por eventos IA (única monetaria)", "Heredado (vig. 16)", "<1,1%", "1,1–<1,3%", "≥1,3%", "Pérdida + provisiones etiquetadas IA; denominador por confirmar"),
    ("OPS-02", "RAF-IA-04", "Disponibilidad de servicios IA críticos", "Heredado (vig. 17)", ">99,5%", "99,0–99,5%", "≤99,0%", "% mensual de endpoints"),
    ("TER-01", "RAF-IA-05", "Proveedores IA alto riesgo evaluados en 12 m", "Heredado (vig. 22)", "100%", "95–<100%", "<95%", "Evaluados ÷ total"),
    ("TER-02", "RAF-IA-05", "Proveedores IA con riesgos AC sin plan", "Heredado (vig. 22)", "0", "—", "≥1", "Conteo mensual"),
    ("TER-03", "RAF-IA-05", "Concentración en un proveedor o modelo", "Propio IA", "≤2", "3–5", "≥6", "Grupo más grande; cada iniciativa hereda el color"),
    ("MRM-01", "RAF-IA-06", "Alucinaciones financieras materiales", "Propio IA", "<0,25%", "0,25–<0,50%", "≥0,50%", "Errores ÷ respuestas evaluadas"),
    ("MRM-02", "RAF-IA-06", "Respuestas tóxicas", "Propio IA", "<0,20%", "0,20–<0,50%", "≥0,50%", "Tóxicas ÷ evaluadas"),
    ("MRM-03", "RAF-IA-06", "Fallas ante pruebas adversariales", "Propio IA", "<1,0%", "1,0–<2,0%", "≥2,0%", "Fallidas ÷ ejecutadas"),
    ("MRM-04", "RAF-IA-06", "Deterioro del desempeño vs. validación", "Propio IA", "<10%", "10–<15%", "≥15%", "(validada − actual) ÷ validada"),
]
HOY = {"GOB-03": "Sí: Riesgo residual (Detalle riesgos)"}

K = sheet("Catalogo_Apetito", ORANGE)
title(K, "Catalogo_Apetito · dimensiones y métricas de apetito (to be)", "Fuente: PPT Comité Gobierno IA v35 (S8–S11 y anexos S15–S17). Una métrica de apetito es un control de la evaluación con semáforo.", tobe=True)
put(K, 4, 1, "Dimensiones (S8)", bold=True, color=ORANGE)
colrow(K, 5, 1, [f"col {i+1}" for i in range(7)])
header(K, 6, 1, ["Código", "Dimensión", "Apetito (hasta)", "Ámbar", "Límite (desde)", "Dueño (S12)", "Casos en rojo hoy (cartera)"], fill=ORANGE)
for i, d in enumerate(DIMS):
    r = 7 + i
    for j, v in enumerate(d): put(K, r, 1 + j, v, bold=(j == 0))
    put(K, r, 7, None, inp=True)
DR1, DR2 = 7, 12
note(K, 13, 1, "Dimensión: n.º de iniciativas materiales (N1–N3) en producción con ≥1 métrica en rojo. 'Casos en rojo hoy' es un dato de la cartera que hoy no existe: se deja en blanco.", 7, 26)
put(K, 15, 1, "Métricas de apetito = controles de apetito (S9–S11, S15–S17)", bold=True, color=ORANGE)
colrow(K, 16, 1, [f"col {i+1}" for i in range(11)])
header(K, 17, 1, ["Código", "Cód. dimensión", "Dimensión", "Métrica de apetito", "Origen", "Verde", "Ámbar", "Rojo", "Cómo se cuenta (anexo)", "Dueño", "¿Existe el dato hoy en la base?"], fill=ORANGE)
for i, m in enumerate(MET):
    r = 18 + i
    put(K, r, 1, m[0], bold=True); put(K, r, 2, m[1]); put(K, r, 3, f"=VLOOKUP(B{r},$A${DR1}:$F${DR2},2,FALSE)").fill = GFILL
    put(K, r, 4, m[2], wrap=True); put(K, r, 5, m[3]); put(K, r, 6, m[4]); put(K, r, 7, m[5]); put(K, r, 8, m[6]); put(K, r, 9, m[7], wrap=True)
    put(K, r, 10, f"=VLOOKUP(B{r},$A${DR1}:$F${DR2},6,FALSE)").fill = GFILL
    put(K, r, 11, HOY.get(m[0], "No"), bold=(m[0] in HOY))
    K.row_dimensions[r].height = 26
M1, M2 = 18, 36
widths(K, [10, 12, 22, 40, 15, 12, 14, 12, 38, 16, 22])
K.freeze_panes = "B7"

MA = sheet("BD_Metricas_Apetito", ORANGE)
title(MA, "BD_Metricas_Apetito · resultado de cada métrica por iniciativa (to be)",
      "Tabla nueva: 19 filas por iniciativa. La especialidad registra el valor y el semáforo (celdas amarillas). Solo GOB-03 se calcula hoy con la base.", tobe=True)
macols = ["ID control apetito", "ID IA", "Código métrica", "Métrica de apetito", "Cód. dimensión", "Dimensión", "Umbral rojo", "Valor medido", "Semáforo registrado", "Semáforo", "Responsable", "Fuente del dato"]
colrow(MA, 3, 1, [f"col {i+1}" for i in range(len(macols))])
header(MA, 4, 1, macols, fill=ORANGE)
def vk(r, n): return f"=VLOOKUP($C{r},Catalogo_Apetito!$A${M1}:$K${M2},{n},FALSE)"
r = 5
for cod in IDS:
    for m in MET:
        put(MA, r, 1, f'=B{r}&"-"&C{r}').fill = GFILL
        put(MA, r, 2, cod); put(MA, r, 3, m[0], bold=True)
        for c, n in [(4, 4), (5, 2), (6, 3), (7, 8), (11, 10)]:
            put(MA, r, c, vk(r, n), wrap=(c == 4)).fill = GFILL
        put(MA, r, 8, None, inp=True)
        if m[0] == "GOB-03":
            f = (f'=IF(COUNTIFS(BD_Riesgos!$C:$C,B{r},BD_Riesgos!$H:$H,"Crítico")>0,"Rojo",'
                 f'IF(COUNTIFS(BD_Riesgos!$C:$C,B{r},BD_Riesgos!$H:$H,"Alto")>0,"Ámbar",'
                 f'IF(COUNTIFS(BD_Riesgos!$C:$C,B{r})=COUNTIFS(BD_Riesgos!$C:$C,B{r},BD_Riesgos!$H:$H,"Bajo"),"Verde","")))')
            put(MA, r, 9, f).fill = GFILL
            put(MA, r, 12, "Calculado: Crítico → Rojo, Alto → Ámbar, todo Bajo → Verde (S15). Moderado y Relevante no tienen regla en la PPT.", wrap=True)
        else:
            put(MA, r, 9, None, inp=True); put(MA, r, 12, "No existe en la base")
        put(MA, r, 10, f'=IF(I{r}="","Sin dato",I{r})', bold=True, align=CENTER).fill = GFILL
        MA.row_dimensions[r].height = 26 if m[0] != "GOB-03" else 40
        r += 1
MA_LAST = r - 1
sem_cf(MA, f"J5:J{MA_LAST}")
dv = DataValidation(type="list", formula1='"Verde,Ámbar,Rojo"', allow_blank=True); MA.add_data_validation(dv)
for rr in range(5, MA_LAST + 1):
    if MA.cell(row=rr, column=3).value != "GOB-03": dv.add(f"I{rr}")
MA.freeze_panes = "D5"; MA.auto_filter.ref = f"A4:L{MA_LAST}"
widths(MA, [17, 10, 9, 36, 11, 20, 11, 10, 11, 10, 15, 40])

# =====================================================================
# 3. Tablón general
# =====================================================================
T = sheet("Tablon_General", "00B050")
title(T, "Tablón general · iniciativa × control × dimensión",
      "Una fila por control. Solo se escribe el ID del control y su origen (col 10–11); lo demás se trae con BUSCARV. El semáforo aparece en la columna de su dimensión.")
for rng, txt, fill in [("A4:I4", "Iniciativa (BD_Iniciativas)", BLUE), ("J4:Q4", "Control (BD_Controles o BD_Metricas_Apetito)", BLUE), ("R4:W4", "Dimensiones · semáforo del control (to be)", ORANGE)]:
    T.merge_cells(rng); c = T[rng.split(":")[0]]; c.value = txt; c.font = font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=fill); c.alignment = CENTER
th = ["Código", "Nombre iniciativa", "Estado", "TierAIRiskTeam", "Categoría IA", "Tipo de Usuarios", "Tipo de solución", "Empresa", "HerramientaUsuario",
      "ID control", "Origen", "Control", "¿Métrica de apetito?", "Código métrica", "Equipo evaluador", "Taxonomía del riesgo", "Dimensión"] + \
     [f"=Catalogo_Apetito!B{DR1+i}" for i in range(6)]
header(T, 5, 1, th, height=48)
for j in range(18, 24): T.cell(row=5, column=j).fill = PatternFill("solid", fgColor=ORANGE)
T.cell(row=5, column=17).fill = PatternFill("solid", fgColor=ORANGE)
keys = []
for cod in IDS:
    for m in MET: keys.append((f"{cod}-{m[0]}", "Apetito"))
    for _, x in ct[ct["ID IA"] == cod].iterrows(): keys.append((int(x["ID Control"]), "RNF"))
for k, (key, orig) in enumerate(keys):
    r = 6 + k
    put(T, r, 10, key, inp=True); put(T, r, 11, orig, inp=True, align=CENTER)
    ap = lambda n: f"VLOOKUP($J{r},BD_Metricas_Apetito!$A:$L,{n},FALSE)"
    rc = lambda n: f"VLOOKUP($J{r},BD_Controles!$A:$K,{n},FALSE)"
    put(T, r, 1, f'=IF($K{r}="Apetito",{ap(2)},{rc(9)})', bold=True)
    for c, n in [(2, 2), (3, 4), (4, 10), (5, 8), (6, 7), (7, 5), (8, 6), (9, 9)]:
        put(T, r, c, f"=VLOOKUP($A{r},BD_Iniciativas!$A:$K,{n},FALSE)", wrap=(c in (2, 9)))
    put(T, r, 12, f'=IF($K{r}="Apetito",{ap(4)},{rc(5)})', wrap=True)
    put(T, r, 13, f'=IF($K{r}="Apetito","Sí","No")', align=CENTER, bold=True)
    put(T, r, 14, f'=IF($K{r}="Apetito",{ap(3)},"")', align=CENTER)
    put(T, r, 15, f'=IF($K{r}="Apetito","Especialidad (to be)",{rc(3)})')
    put(T, r, 16, f'=IF($K{r}="Apetito","",{rc(10)})')
    put(T, r, 17, f'=IF($K{r}="Apetito",{ap(5)},"Sin asignar (to be)")')
    for i in range(6):
        put(T, r, 18 + i, f'=IF($Q{r}=Catalogo_Apetito!$A${DR1+i},{ap(10)},"")', align=CENTER, bold=True)
    T.row_dimensions[r].height = 30
T_LAST = 5 + len(keys)
sem_cf(T, f"R6:W{T_LAST}")
T.conditional_formatting.add(f"M6:N{T_LAST}", FormulaRule(formula=['$M6="Sí"'], fill=PatternFill("solid", fgColor=ORLIGHT), font=Font(name=F, bold=True, color=ORANGE)))
T.conditional_formatting.add(f"A6:W{T_LAST}", FormulaRule(formula=['$A6<>$A5'], border=Border(top=Side(style="medium", color=NAVY))))
T.auto_filter.ref = f"A5:W{T_LAST}"; T.freeze_panes = "C6"
note(T, T_LAST + 2, 1, "Fórmulas: col 1 = BUSCARV del ID control en BD_Metricas_Apetito (si es Apetito) o BD_Controles (si es RNF). Col 2–9 = BUSCARV del código en BD_Iniciativas. Col 18–23 = semáforo si la dimensión del control coincide con la columna. Los controles RNF no tienen dimensión ni semáforo en la base: quedan en blanco hasta el to be.", 23, 40)
widths(T, [10, 24, 12, 9, 12, 12, 15, 9, 22, 16, 9, 40, 9, 9, 12, 20, 12, 11, 11, 11, 11, 11, 11])

# =====================================================================
# 4. Apetito
# =====================================================================
A = sheet("Apetito", "C00000")
title(A, "Apetito · ¿qué iniciativas pasan por la ruta del apetito?",
      "Regla (S3, S6, S7): si alguna métrica de apetito está en Rojo, la iniciativa pasa por la ruta del apetito. Manda el peor semáforo; sin puntaje agregado.")
put(A, 4, 1, "1. Resumen por iniciativa", bold=True, color=NAVY)
ah = ["Código", "Nombre", "Estado", "TierAIRiskTeam", "Métricas", "Verde", "Ámbar", "Rojo", "Sin dato"] + \
     [f"=Catalogo_Apetito!B{DR1+i}" for i in range(6)] + ["¿Pasa por la ruta del apetito?"]
header(A, 5, 1, ah, height=48)
for k in range(len(IDS)):
    r = 6 + k; src = 5 + k
    put(A, r, 1, f"=BD_Iniciativas!A{src}", bold=True)
    for c, col in [(2, "B"), (3, "D"), (4, "J")]: put(A, r, c, f"=BD_Iniciativas!{col}{src}", wrap=(c == 2))
    put(A, r, 5, f"=COUNTIF(BD_Metricas_Apetito!$B:$B,$A{r})", align=CENTER)
    for c, s in [(6, "Verde"), (7, "Ámbar"), (8, "Rojo"), (9, "Sin dato")]:
        put(A, r, c, f'=COUNTIFS(BD_Metricas_Apetito!$B:$B,$A{r},BD_Metricas_Apetito!$J:$J,"{s}")', align=CENTER)
    for i in range(6):
        d = f"Catalogo_Apetito!$A${DR1+i}"
        cnt = lambda s: f'COUNTIFS(BD_Metricas_Apetito!$B:$B,$A{r},BD_Metricas_Apetito!$E:$E,{d},BD_Metricas_Apetito!$J:$J,"{s}")'
        tot = f"COUNTIFS(BD_Metricas_Apetito!$B:$B,$A{r},BD_Metricas_Apetito!$E:$E,{d})"
        put(A, r, 10 + i, f'=IF({cnt("Rojo")}>0,"Rojo",IF({cnt("Ámbar")}>0,"Ámbar",IF({cnt("Verde")}={tot},"Verde","Sin dato")))', align=CENTER, bold=True)
    put(A, r, 16, f'=IF(H{r}>0,"Sí",IF(I{r}>0,"Sin conclusión: faltan "&I{r}&" datos","No"))', bold=True, wrap=True, align=CENTER)
    A.row_dimensions[r].height = 36
sem_cf(A, f"J6:O{5+len(IDS)}")
A.conditional_formatting.add(f"P6:P{5+len(IDS)}", FormulaRule(formula=['P6="Sí"'], fill=PatternFill("solid", fgColor=SEM["Rojo"]), font=Font(name=F, bold=True, color=SEMF["Rojo"])))
note(A, 6 + len(IDS), 1, "Dimensión: Rojo si alguna métrica está en rojo; Ámbar si alguna en ámbar; Verde solo si todas están en verde; si no, Sin dato.", 16)

r0 = 10
put(A, r0, 1, "2. Detalle de la iniciativa", bold=True, color=NAVY)
put(A, r0 + 1, 1, "Iniciativa ▸", bold=True); put(A, r0 + 1, 2, IDS[0], inp=True, bold=True)
dvs = DataValidation(type="list", formula1=f"=$A$6:$A${5+len(IDS)}"); A.add_data_validation(dvs); dvs.add(f"B{r0+1}")
SEL = f"$B${r0+1}"
info = [("Nombre", f"=VLOOKUP({SEL},BD_Iniciativas!$A:$K,2,FALSE)"),
        ("Estado", f"=VLOOKUP({SEL},BD_Iniciativas!$A:$K,4,FALSE)"),
        ("Nivel de triaje (N1–N5)", f'=IF(VLOOKUP({SEL},BD_Iniciativas!$A:$K,10,FALSE)="(vacío)","Falta: no hay nivel en la base",VLOOKUP({SEL},BD_Iniciativas!$A:$K,10,FALSE))'),
        ("¿Pasa por la ruta del apetito?", f"=VLOOKUP({SEL},$A$6:$P${5+len(IDS)},16,FALSE)"),
        ("Métricas en rojo", f'=VLOOKUP({SEL},$A$6:$P${5+len(IDS)},8,FALSE)&" de 19"')]
for i, (lab, f) in enumerate(info):
    rr = r0 + 2 + i
    put(A, rr, 1, lab, bold=True, fill=GREY); put(A, rr, 2, f, bold=(i == 3)); A.merge_cells(f"B{rr}:E{rr}")
A.conditional_formatting.add(f"B{r0+5}", FormulaRule(formula=[f'B{r0+5}="Sí"'], fill=PatternFill("solid", fgColor=SEM["Rojo"]), font=Font(name=F, bold=True, color=SEMF["Rojo"])))

r1 = r0 + 8   # detalle de métricas
put(A, r1, 1, "3. Detalle de las 19 métricas de apetito de la iniciativa", bold=True, color=NAVY)
header(A, r1 + 1, 1, ["Código", "Dimensión", "Métrica de apetito", "", "", "Verde", "Ámbar", "Rojo", "Valor medido", "Semáforo", "Responsable", "Fuente del dato", "", "", "", ""], height=30)
A.merge_cells(f"C{r1+1}:E{r1+1}"); A.merge_cells(f"L{r1+1}:P{r1+1}")
for i, m in enumerate(MET):
    rr = r1 + 2 + i
    key = f'{SEL}&"-"&A{rr}'
    put(A, rr, 1, m[0], bold=True)
    put(A, rr, 2, f"=VLOOKUP(A{rr},Catalogo_Apetito!$A${M1}:$K${M2},3,FALSE)")
    put(A, rr, 3, f"=VLOOKUP(A{rr},Catalogo_Apetito!$A${M1}:$K${M2},4,FALSE)", wrap=True); A.merge_cells(f"C{rr}:E{rr}")
    for c, n in [(6, 6), (7, 7), (8, 8)]: put(A, rr, c, f"=VLOOKUP(A{rr},Catalogo_Apetito!$A${M1}:$K${M2},{n},FALSE)", align=CENTER)
    put(A, rr, 9, f'=IF(VLOOKUP({key},BD_Metricas_Apetito!$A:$L,8,FALSE)="","—",VLOOKUP({key},BD_Metricas_Apetito!$A:$L,8,FALSE))', align=CENTER)
    put(A, rr, 10, f"=VLOOKUP({key},BD_Metricas_Apetito!$A:$L,10,FALSE)", align=CENTER, bold=True)
    put(A, rr, 11, f"=VLOOKUP({key},BD_Metricas_Apetito!$A:$L,11,FALSE)")
    put(A, rr, 12, f"=VLOOKUP({key},BD_Metricas_Apetito!$A:$L,12,FALSE)", wrap=True); A.merge_cells(f"L{rr}:P{rr}")
    A.row_dimensions[rr].height = 26
sem_cf(A, f"J{r1+2}:J{r1+20}")
A.conditional_formatting.add(f"A{r1+2}:P{r1+20}", FormulaRule(formula=[f'$B{r1+2}<>$B{r1+1}'], border=Border(top=Side(style="medium", color=NAVY))))

r2 = r1 + 23   # quién decide
put(A, r2, 1, "4. Quién decide: cupo por dimensión (S6, S7)", bold=True, color=NAVY)
header(A, r2 + 1, 1, ["Código", "Dimensión", "Semáforo de la iniciativa", "Casos en rojo hoy (cartera)", "Límite (desde)", "Instancia por dimensión"], height=36)
for i in range(6):
    rr = r2 + 2 + i
    put(A, rr, 1, f"=Catalogo_Apetito!A{DR1+i}", bold=True); put(A, rr, 2, f"=Catalogo_Apetito!B{DR1+i}")
    put(A, rr, 3, f"=INDEX($J$6:$O${5+len(IDS)},MATCH({SEL},$A$6:$A${5+len(IDS)},0),{i+1})", align=CENTER, bold=True)
    put(A, rr, 4, f'=IF(Catalogo_Apetito!G{DR1+i}="","Falta",Catalogo_Apetito!G{DR1+i})', align=CENTER)
    put(A, rr, 5, f"=Catalogo_Apetito!E{DR1+i}", align=CENTER)
    put(A, rr, 6, f'=IF(C{rr}<>"Rojo","—",IF(D{rr}="Falta","Comité RNF o CAR (falta cupo)",IF(D{rr}+1>=E{rr},"CAR","Comité RNF")))', bold=True)
sem_cf(A, f"C{r2+2}:C{r2+7}")
rr = r2 + 8
put(A, rr, 1, "Instancia que decide (G3)", bold=True, fill=GREY); A.merge_cells(f"A{rr}:B{rr}")
rng = f"F{r2+2}:F{r2+7}"
put(A, rr, 3, (f'=IF(COUNTIF({rng},"CAR")>0,"CAR",IF(COUNTIF({rng},"Comité RNF")>0,"Comité de Riesgo No Financiero Corp",'
               f'IF(COUNTIF({rng},"Comité RNF o CAR (falta cupo)")>0,"Comité RNF o CAR: falta el cupo de la cartera",'
               f'IF(COUNTIF(C{r2+2}:C{r2+7},"Ámbar")>0,"Gerencia Owner + Gerencia de Riesgos",'
               f'IF(COUNTIF(C{r2+2}:C{r2+7},"Sin dato")>0,"Sin conclusión: faltan datos","Autonomías vigentes de RNF")))))'), bold=True)
A.merge_cells(f"C{rr}:F{rr}")
note(A, rr + 1, 1, "Rojo y la dimensión queda bajo el límite → Comité RNF. Rojo y la dimensión llega al límite → CAR (Directorio informado). Con varios rojos manda la instancia más exigente. Algún ámbar sin rojo → Gerencias. Todo verde → autonomías RNF.", 16, 26)

r3 = rr + 3
put(A, r3, 1, "5. Pasos de la ruta (S3)", bold=True, color=NAVY)
header(A, r3 + 1, 1, ["Paso", "Gate", "Qué pasa", "", "", "Responsable", "", ""], height=24)
A.merge_cells(f"C{r3+1}:E{r3+1}"); A.merge_cells(f"F{r3+1}:H{r3+1}")
STEPS = [("1. Registrar", "—", "Registro en el inventario con código único", "1.ª línea · Programa IA"),
         ("2. Clasificar (triaje)", "G1", "Nivel N1–N5 y categoría de la Ley IA; asigna ruta de atención y SLA", "2.ª línea / AI Risk Team"),
         ("3. Evaluar", "G2", "Las especialidades evalúan los controles; semáforo por dimensión", "MRM · Legal · Ciber · RNF · Terceros · Cumplimiento"),
         ("4. Decidir", "G3", "Se cruza el resultado con el cupo de la dimensión", "Gerencia, Comité RNF o CAR"),
         ("5. Monitorear", "—", "Tablero mensual; un rojo o un cambio material reabre la ruta", "1.ª y 2.ª línea · AI Risk Officer")]
for i, s in enumerate(STEPS):
    rr = r3 + 2 + i
    put(A, rr, 1, s[0], bold=True); put(A, rr, 2, s[1], align=CENTER); put(A, rr, 3, s[2], wrap=True); A.merge_cells(f"C{rr}:E{rr}")
    put(A, rr, 6, s[3], wrap=True); A.merge_cells(f"F{rr}:H{rr}"); A.row_dimensions[rr].height = 26
widths(A, [18, 24, 14, 13, 12, 10, 10, 10, 10, 11, 14, 12, 12, 12, 12, 16])
A.freeze_panes = "B6"

# =====================================================================
# 5. Modelo entidad-relación
# =====================================================================
ER = sheet("Modelo_ER", NAVY)
title(ER, "Modelo entidad-relación · tablas actuales y cómo se unen",
      "As is: 6 tablas (1 del Playbook y 5 del Reporte iniciativas IA). To be (naranja): 2 tablas nuevas para las métricas de apetito.")
def erbox(r, c, name, fields, tobe=False, w=2):
    fill = ORANGE if tobe else NAVY
    ER.merge_cells(start_row=r, start_column=c, end_row=r, end_column=c + w - 1)
    h = ER.cell(row=r, column=c, value=name); h.font = font(bold=True, color="FFFFFF"); h.fill = PatternFill("solid", fgColor=fill); h.alignment = CENTER
    for i, f in enumerate(fields):
        ER.merge_cells(start_row=r + 1 + i, start_column=c, end_row=r + 1 + i, end_column=c + w - 1)
        cell = ER.cell(row=r + 1 + i, column=c, value=f)
        bold = f.startswith("🔑") or f.startswith("🔗")
        cell.font = font(bold=bold, color=(ORANGE if tobe and not bold else "000000")); cell.fill = PatternFill("solid", fgColor=(ORLIGHT if tobe else "FFFFFF"))
        cell.alignment = Alignment(vertical="center")
    for rr in range(r, r + 1 + len(fields)):
        for cc in range(c, c + w):
            x = ER.cell(row=rr, column=cc); x.border = Border(left=Side(style="medium", color=fill) if cc == c else None,
                                                             right=Side(style="medium", color=fill) if cc == c + w - 1 else None,
                                                             top=Side(style="medium", color=fill) if rr == r else None,
                                                             bottom=Side(style="medium", color=fill) if rr == r + len(fields) else None)
def link(r, c, txt, down=False):
    cell = ER.cell(row=r, column=c, value=txt); cell.font = font(bold=True, color=NAVY, size=8); cell.alignment = CENTER
erbox(5, 1, "Playbook · IniciativasVistaActual", ["🔑 Código (limpiar saltos de línea)", "Empresa", "Tipo de Usuarios", "Categoría IA", "HerramientaUsuario", "TierAIRiskTeam", "Nombre PO", "EstadoRegistroValor"])
link(6, 3, "1 : 1\n─────▶\nCódigo")
erbox(5, 4, "Reporte · Iniciativas Playbook", ["🔑 Código", "Nombre Iniciativa", "Descripción Iniciativa", "Estado", "Tipo de solución"])
link(6, 6, "1 : N\n─────▶\nCódigo = ID IA")
erbox(5, 7, "Reporte · Detalle evaluaciones", ["🔑 IDCuestionario", "🔗 ID IA", "Equipo evaluador", "Estado", "Fecha Inicio / Fin", "Gestor · Consultor"])
link(6, 9, "1 : N\n─────▶\nIDCuestionario")
erbox(5, 10, "Reporte · Detalle riesgos", ["🔑 ID Riesgo (+ IdCuestionario)", "🔗 IdCuestionario", "🔗 ID IA", "Descripción riesgo", "Taxonomía", "Riesgo residual", "Exposición residual"])
link(6, 12, "1 : N\n─────▶\nID Riesgo")
erbox(5, 13, "Reporte · Detalle controles", ["🔑 ID Control", "🔗 ID Riesgo", "Equipo evaluador", "Categoría", "Descripción", "Naturaleza · Tipo", "¿Qué mitiga?"])
link(14, 11, "1 : N  ▼\nIdCuestionario + ID Riesgo")
erbox(16, 10, "Reporte · Detalle planes", ["🔑 ID Plan", "🔗 IdCuestionario + ID Riesgo", "🔗 ID IA", "Descripción del plan", "Fechas de fin", "Estado ejecución / aprobación"])
link(14, 5, "1 : N  ▼\nCódigo = ID IA")
erbox(16, 4, "TO BE · Métricas de apetito por iniciativa", ["🔑 ID IA + Código métrica", "🔗 ID IA", "🔗 Código métrica", "Valor medido", "Semáforo", "Responsable"], tobe=True)
link(17, 3, "N : 1\n◀─────\nCódigo métrica")
erbox(16, 1, "TO BE · Catálogo de apetito (PPT v35)", ["🔑 Código métrica", "🔗 Cód. dimensión", "Métrica", "Verde / Ámbar / Rojo", "Dueño"], tobe=True)
for rr in (6, 17): ER.row_dimensions[rr].height = 36
ER.row_dimensions[14].height = 30
note(ER, 23, 1, "🔑 llave de la tabla · 🔗 campo para unir con otra tabla. To be: la métrica de apetito se registra como un control más en Detalle controles, con un campo que la identifique.", 14)

put(ER, 25, 1, "Relaciones y cobertura hoy (base completa)", bold=True, color=NAVY)
header(ER, 26, 1, ["#", "Tabla 1", "Campo", "Tabla 2", "Campo", "Relación", "Cobertura hoy", "", "", "Observación", "", "", "", ""], height=24)
for rg in ("G26:I26", "J26:N26"): ER.merge_cells(rg)
RELS = [
    ("Playbook", "Código", "Iniciativas Playbook", "Código", "1 : 1", "448 de 459 cruzan tras limpiar el código (147 sin limpiar)", "El código del Playbook trae saltos de línea; limpiar con ESPACIOS(LIMPIAR())"),
    ("Iniciativas Playbook", "Código", "Detalle evaluaciones", "ID IA", "1 : N", "162 de 162 evaluaciones; 150 iniciativas evaluadas", "Una iniciativa puede tener varias evaluaciones"),
    ("Detalle evaluaciones", "IDCuestionario", "Detalle riesgos", "IdCuestionario", "1 : N", "167 de 167 riesgos; 67 evaluaciones con riesgos", "Detalle riesgos también trae ID IA directo"),
    ("Detalle riesgos", "ID Riesgo", "Detalle controles", "ID Riesgo", "1 : N", "208 de 208 controles; 72 riesgos con controles", "ID Riesgo no es único: 155 únicos en 167 filas; 9 riesgos en más de 1 iniciativa (16 controles ambiguos)"),
    ("Detalle riesgos", "IdCuestionario + ID Riesgo", "Detalle planes", "IdCuestionario + ID Riesgo", "1 : N", "173 de 173 filas (83 planes)", "Llave doble para no mezclar evaluaciones"),
    ("Iniciativas Playbook", "Código", "TO BE · Métricas de apetito", "ID IA", "1 : N", "No existe", "19 métricas por iniciativa"),
    ("TO BE · Catálogo de apetito", "Código métrica", "TO BE · Métricas de apetito", "Código métrica", "1 : N", "No existe", "Umbrales y dueño de la PPT v35"),
]
for i, rl in enumerate(RELS):
    rr = 27 + i; tobe = "TO BE" in rl[0] or "TO BE" in rl[2]
    put(ER, rr, 1, i + 1, align=CENTER)
    for j, v in enumerate(rl[:5]): put(ER, rr, 2 + j, v, wrap=True, color=(ORANGE if tobe else None))
    put(ER, rr, 7, rl[5], wrap=True); ER.merge_cells(f"G{rr}:I{rr}")
    put(ER, rr, 10, rl[6], wrap=True); ER.merge_cells(f"J{rr}:N{rr}")
    ER.row_dimensions[rr].height = 30
put(ER, 35, 1, "En este archivo", bold=True, color=NAVY)
header(ER, 36, 1, ["Tabla fuente", "", "Hoja del archivo", "", "Cómo se une en el archivo", "", "", "", "", "", "", "", "", ""], height=22)
for rg in ("A36:B36", "C36:D36", "E36:N36"): ER.merge_cells(rg)
MAPH = [("Playbook · IniciativasVistaActual", "BD_Playbook", "Col 1 = ESPACIOS(LIMPIAR(código)); BD_Iniciativas la busca con BUSCARV"),
        ("Reporte · Iniciativas Playbook", "BD_Iniciativas", "Llave Código; trae 6 campos de BD_Playbook"),
        ("Reporte · Detalle evaluaciones", "BD_Evaluaciones", "Llave IDCuestionario"),
        ("Reporte · Detalle riesgos", "BD_Riesgos", "Llave ID Riesgo; trae el estado de la evaluación por IdCuestionario"),
        ("Reporte · Detalle planes", "BD_Planes", "Se une por IdCuestionario + ID Riesgo"),
        ("Reporte · Detalle controles", "BD_Controles", "Trae ID IA, taxonomía y residual de BD_Riesgos por ID Riesgo"),
        ("TO BE · Catálogo de apetito", "Catalogo_Apetito", "Dimensiones y 19 métricas de la PPT v35"),
        ("TO BE · Métricas de apetito", "BD_Metricas_Apetito", "Llave ID IA + Código métrica; trae nombre, dimensión y umbral del catálogo")]
for i, (a, b, c) in enumerate(MAPH):
    rr = 37 + i; tobe = a.startswith("TO BE")
    put(ER, rr, 1, a, color=(ORANGE if tobe else None)); ER.merge_cells(f"A{rr}:B{rr}")
    cl = put(ER, rr, 3, b, bold=True); cl.hyperlink = f"#'{b}'!A1"; cl.font = font(bold=True, color="0563C1", underline="single"); ER.merge_cells(f"C{rr}:D{rr}")
    put(ER, rr, 5, c); ER.merge_cells(f"E{rr}:N{rr}")
widths(ER, [16, 16, 13, 16, 16, 13, 16, 16, 13, 16, 16, 13, 16, 16])

# =====================================================================
# 6. Recomendaciones
# =====================================================================
RC = sheet("Recomendaciones", "FFC000")
title(RC, "Recomendaciones para el to be", "Qué hay que añadir a las bases para que el esquema funcione con datos reales.")
header(RC, 4, 1, ["#", "Recomendación", "Por qué (lo que se ve hoy en la base)", "Cambio to be", "Quién", "Prioridad"])
RECS = [
    ("Diferenciar los controles solo IA de los de RNF", "Detalle controles no distingue controles de IA de los RNF generales (208 controles sin marca)", "Campo 'Tipo de control: IA / RNF' en Detalle controles", "RNF · AI Risk Team", "Alta"),
    ("Mostrar el detalle de las métricas de apetito por iniciativa", "Las 19 métricas no existen como registros; solo GOB-03 se obtiene de la base", "Tabla 'Métricas de apetito por iniciativa' con valor, semáforo, umbral y responsable (BD_Metricas_Apetito)", "Especialidades · AI Risk Officer", "Alta"),
    ("Marcar qué control es métrica de apetito", "No hay campo que lo indique", "Campo '¿Métrica de apetito?' + código de métrica (GOB-01…MRM-04)", "AI Risk Officer", "Alta"),
    ("Registrar el semáforo de cada control", "La base no trae resultado ni efectividad del control", "Campo 'Semáforo' (Verde/Ámbar/Rojo) por control y evaluación", "RNF y especialidades", "Alta"),
    ("Asignar la dimensión a cada control", "No hay campo de dimensión; la taxonomía RNF no equivale a las 6 dimensiones", "Campo 'Dimensión' (RAF-IA-01…06) en Detalle controles", "AI Risk Officer", "Alta"),
    ("Agregar ID IA e IdCuestionario a Detalle controles", "Solo trae ID Riesgo; 9 riesgos aparecen en más de 1 iniciativa (16 controles ambiguos)", "Llave completa: ID IA + IdCuestionario + ID Riesgo + ID Control", "Responsable de la base", "Alta"),
    ("Registrar el nivel de triaje N1–N5", "TierAIRiskTeam vacío en las 2 iniciativas; sin campo de materialidad", "Campo 'Nivel N1–N5' y 'Material (N1–N3)' por iniciativa", "AI Risk Team", "Alta"),
    ("Código único y limpio en el Playbook", "Sin limpiar solo cruzan 147 de 459; limpiando, 448", "Código sin saltos de línea ni espacios, validado al registrar", "Programa IA", "Media"),
    ("Definir la regla de GOB-03 para Moderado y Relevante", "La PPT solo define bajo/medio, alto y crítico; la base usa 5 niveles", "Tabla de equivalencia residual RNF → semáforo", "AI Risk Officer · RNF", "Media"),
    ("Etiquetar riesgos y controles con las 11 categorías IA", "Los riesgos IA no están separados (PPT S2)", "Campo 'Categoría IA' con el catálogo de 11 categorías", "RNF · AI Risk Team", "Media"),
    ("Conseguir la fuente de las 18 métricas sin dato", "No existen en la base: Legal, Ciber, Operativo, Terceros y MRM", "Carga mensual por dueño de métrica", "Legal · Ciber · RNF · Terceros · MRM", "Media"),
    ("Medir el cupo de la cartera por dimensión", "No se sabe cuántos casos en rojo hay hoy; sin eso no se distingue Comité RNF de CAR", "Conteo mensual de iniciativas materiales en producción con rojo", "AI Risk Officer", "Media"),
    ("Una sola fuente para el estado de la iniciativa", "BCP-0312: '5. Despliegue' en el Reporte e 'Ideación' en el Playbook", "Definir la fuente oficial del estado", "Programa IA", "Baja"),
    ("Responsable y fecha de evaluación del control", "La base no trae RACI ni vigencia del control", "Campos 'Responsable', 'Validador' y 'Fecha de evaluación'", "Especialidades", "Baja"),
    ("Automatizar la carga de las tablas", "Hoy las bases se cruzan a mano", "Consultas (Power Query) con las llaves del Modelo_ER", "Equipo de datos", "Baja"),
]
for i, rc in enumerate(RECS):
    rr = 5 + i
    put(RC, rr, 1, i + 1, align=CENTER)
    for j, v in enumerate(rc): put(RC, rr, 2 + j, v, wrap=True, bold=(j == 0))
    RC.row_dimensions[rr].height = 40
RC.conditional_formatting.add(f"F5:F{4+len(RECS)}", FormulaRule(formula=['F5="Alta"'], fill=PatternFill("solid", fgColor=SEM["Rojo"]), font=Font(name=F, bold=True, color=SEMF["Rojo"])))
RC.conditional_formatting.add(f"F5:F{4+len(RECS)}", FormulaRule(formula=['F5="Media"'], fill=PatternFill("solid", fgColor=SEM["Ámbar"]), font=Font(name=F, bold=True, color=SEMF["Ámbar"])))
widths(RC, [4, 34, 44, 44, 24, 9])
RC.freeze_panes = "A5"

# =====================================================================
# 0. Inicio
# =====================================================================
S = wb["Sheet"]; S.title = "Inicio"; S.sheet_view.showGridLines = False; S.sheet_properties.tabColor = NAVY
title(S, "Esquema to be · controles de apetito de riesgo IA (BCP)",
      "Propuesta de esquema. Ejemplo con 2 iniciativas: BCP-0312 y BCP-0086. Fuentes: Reporte iniciativas IA, Playbook 20.11 y PPT Comité Gobierno IA v35.")
S["A4"] = "Idea"; S["A4"].font = font(bold=True, color=NAVY)
S["B4"] = "Las métricas de apetito son controles de la evaluación de riesgos, dentro de 6 dimensiones, con un semáforo por control. Si alguna está en rojo, la iniciativa pasa por la ruta del apetito."
S["B4"].font = font(size=10); S["B4"].alignment = WRAP; S.merge_cells("B4:L4"); S.row_dimensions[4].height = 30
S["A6"] = "Flujo"; S["A6"].font = font(bold=True, color=NAVY)
def box(r, c, txt, fill, w=2, h=1, fc="FFFFFF"):
    S.merge_cells(start_row=r, start_column=c, end_row=r + h - 1, end_column=c + w - 1)
    cell = S.cell(row=r, column=c, value=txt); cell.fill = PatternFill("solid", fgColor=fill); cell.font = font(bold=True, color=fc); cell.alignment = CENTER
def arr(r, c):
    cell = S.cell(row=r, column=c, value="▶"); cell.font = font(size=14, bold=True, color=NAVY); cell.alignment = CENTER
box(8, 1, "1. Fuentes (as is)\nPlaybook + Reporte\niniciativas IA", "D9D9D9", 2, 3, "000000"); arr(9, 3)
box(8, 4, "2. Modelo_ER\ncómo se unen\nlas tablas", NAVY, 2, 3); arr(9, 6)
box(8, 7, "3. Módulos BD_\n6 tablas as is\n+ 2 tablas to be", BLUE, 2, 3); arr(9, 9)
box(8, 10, "4. Tablon_General\niniciativa × control\n× dimensión", "00B050", 2, 3); arr(9, 12)
box(8, 13, "5. Apetito\n¿ruta del apetito?\nquién decide", "C00000", 2, 3)
for rr in range(8, 11): S.row_dimensions[rr].height = 20
S["A13"] = "Hojas"; S["A13"].font = font(bold=True, color=NAVY)
header(S, 14, 1, ["Hoja", "", "Qué contiene", "", "", "", "", "Estado", ""], height=22)
for rg in ("A14:B14", "C14:G14", "H14:I14"): S.merge_cells(rg)
HOJAS = [("Modelo_ER", "Tablas actuales, sus llaves y cómo se unen (con cobertura real)", "As is + to be"),
         ("BD_Playbook", "Inventario: empresa, tipo de usuario, categoría IA, herramienta, Tier, PO", "As is"),
         ("BD_Iniciativas", "Ficha de la iniciativa (Reporte + Playbook)", "As is"),
         ("BD_Evaluaciones", "Cuestionarios de evaluación", "As is"),
         ("BD_Riesgos", "Riesgos, taxonomía y residual", "As is"),
         ("BD_Planes", "Planes de acción por riesgo", "As is"),
         ("BD_Controles", "Controles de la evaluación", "As is"),
         ("Catalogo_Apetito", "6 dimensiones y 19 métricas con umbrales (PPT v35)", "To be"),
         ("BD_Metricas_Apetito", "Valor y semáforo de cada métrica por iniciativa", "To be"),
         ("Tablon_General", "Una fila por control; semáforo en su dimensión", "To be"),
         ("Apetito", "Resumen, detalle de las 19 métricas, quién decide y pasos de la ruta", "To be"),
         ("Recomendaciones", "Qué añadir a las bases para el to be", "—")]
for i, (h, d, e) in enumerate(HOJAS):
    rr = 15 + i
    c = put(S, rr, 1, h, bold=True); c.hyperlink = f"#'{h}'!A1"; c.font = font(bold=True, color="0563C1", underline="single"); S.merge_cells(f"A{rr}:B{rr}")
    put(S, rr, 3, d, wrap=True); S.merge_cells(f"C{rr}:G{rr}")
    put(S, rr, 8, e, align=CENTER, color=(ORANGE if e == "To be" else None), bold=(e == "To be")); S.merge_cells(f"H{rr}:I{rr}")
S["A29"] = "Leyenda"; S["A29"].font = font(bold=True, color=NAVY)
leg = [("Encabezado azul", NAVY, "FFFFFF", "Campo que existe hoy (as is)"), ("Encabezado naranja", ORANGE, "FFFFFF", "Tabla o campo nuevo (to be)"),
       ("Celda amarilla", "FFF2CC", "0000FF", "Dato que registra la especialidad (to be)"), ("Celda gris", GREY, "000000", "Fórmula (BUSCARV / CONTAR.SI.CONJUNTO)")]
for i, (a, f, fc, d) in enumerate(leg):
    c = S.cell(row=30 + i, column=1, value=a); c.fill = PatternFill("solid", fgColor=f); c.font = font(bold=True, color=fc); c.border = BOX
    S.merge_cells(f"A{30+i}:B{30+i}"); S.cell(row=30 + i, column=3, value=d).font = font()
for i, k in enumerate(SEM):
    c = S.cell(row=34 + i, column=1, value=k); c.fill = PatternFill("solid", fgColor=SEM[k]); c.font = font(bold=True, color=SEMF[k]); c.border = BOX
    S.merge_cells(f"A{34+i}:B{34+i}")
S.cell(row=37, column=3, value="Sin dato = la base no trae el valor").font = font()
S["A39"] = "Resumen del ejemplo"; S["A39"].font = font(bold=True, color=NAVY)
summ = [("Iniciativas", f"=COUNTA(BD_Iniciativas!A5:A{I_LAST})"), ("Controles RNF (as is)", f"=COUNTA(BD_Controles!A5:A{C_LAST})"),
        ("Métricas de apetito (to be)", f"=COUNTA(BD_Metricas_Apetito!B5:B{MA_LAST})"),
        ("Métricas con dato", f'=COUNTIFS(BD_Metricas_Apetito!J5:J{MA_LAST},"<>Sin dato")'),
        ("Iniciativas en ruta del apetito", f'=COUNTIF(Apetito!P6:P{5+len(IDS)},"Sí")')]
for i, (a, f) in enumerate(summ):
    rr = 40 + i; put(S, rr, 1, a, bold=True, fill=GREY); S.merge_cells(f"A{rr}:C{rr}"); put(S, rr, 4, f, bold=True, align=CENTER)
widths(S, [14, 12, 6, 14, 12, 6, 14, 12, 6, 14, 12, 6, 14, 12])

# orden de hojas
wanted = ["Inicio", "Modelo_ER", "BD_Playbook", "BD_Iniciativas", "BD_Evaluaciones", "BD_Riesgos", "BD_Planes", "BD_Controles",
          "Catalogo_Apetito", "BD_Metricas_Apetito", "Tablon_General", "Apetito", "Recomendaciones"]
wb._sheets = [wb[n] for n in wanted]
wb.active = 0
wb.save(OUT)
print("ok", len(keys), "filas tablón")
