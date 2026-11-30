# Esquema to be de controles de apetito (v2, 30/11/2026)

**Propuesta de esquema (to be), sin supuestos.** Las métricas de apetito son controles de la evaluación de riesgos, dentro de las 6 dimensiones, con un semáforo por control. Si alguna está en rojo, la iniciativa pasa por la ruta del apetito.

**Archivo:** `esquema_controles_apetito_ia_bcp.xlsx` (13 hojas, con un ejemplo de BCP-0312 y BCP-0086).

## Estructura
- **Modelo_ER:** las 6 tablas actuales (Playbook y 5 hojas del Reporte), su llave, con qué ID se unen y la cobertura real. Las 2 tablas nuevas van en naranja.
- **BD_ (6 hojas):** solo campos existentes, unidos con BUSCARV por ID.
- **Catalogo_Apetito y BD_Metricas_Apetito (to be):** las 19 métricas de la PPT v35 y su resultado por iniciativa.
- **Tablon_General:** una fila por control; se escribe el ID y el origen, y el resto se trae con BUSCARV.
- **Apetito:** resumen, detalle de las 19 métricas, quién decide y pasos de la ruta.
- **Recomendaciones:** 15; la primera es diferenciar los controles solo IA de los RNF.

## Resultado del ejemplo
- Solo GOB-03 se calcula con la base. BCP-0312 sale en rojo (residual Crítico) y entra a la ruta del apetito; para saber si decide el Comité RNF o el CAR falta el cupo de la cartera.
- BCP-0086: sin conclusión, faltan los 19 datos.
