import streamlit as st
import pandas as pd

# 1. Configuración de la página
st.set_page_config(page_title="Análisis de Empleo e Ingresos", page_icon="📊", layout="wide")
st.title("📊 Dashboard de Empleo e Ingresos por Sector (2022 - 2025)")
st.markdown("Análisis interactivo de la evolución salarial y fuerza laboral por región y sector económico.")

# 2. Cargar los datos
df = pd.read_csv("datos.csv")

# 3. Barra lateral con filtros
st.sidebar.header("Filtros de búsqueda")
regiones = st.sidebar.multiselect("Selecciona Región:", options=df["Region"].unique(), default=df["Region"].unique())
sectores = st.sidebar.multiselect("Selecciona Sector:", options=df["Sector"].unique(), default=df["Sector"].unique())

# Validación por si el usuario desmarca todos los filtros
if not regiones or not sectores:
    st.warning("⚠️ Por favor, selecciona al menos una región y un sector en el panel izquierdo.")
    st.stop()

# Filtrar la tabla
df_filtrado = df[(df["Region"].isin(regiones)) & (df["Sector"].isin(sectores))]

# 4. Tarjetas de métricas principales (KPIs)
col1, col2, col3, col4 = st.columns(4)
ingreso_medio = df_filtrado["Ingreso_Promedio"].mean()
total_trabajadores = df_filtrado[df_filtrado["Anio"] == 2025]["Trabajadores_Miles"].sum()
sector_top = df_filtrado.groupby("Sector")["Ingreso_Promedio"].mean().idxmax()

# Cálculo de crecimiento salarial 2022 vs 2025
ingreso_2022 = df_filtrado[df_filtrado["Anio"] == 2022]["Ingreso_Promedio"].mean()
ingreso_2025 = df_filtrado[df_filtrado["Anio"] == 2025]["Ingreso_Promedio"].mean()
crecimiento = ((ingreso_2025 - ingreso_2022) / ingreso_2022) * 100

col1.metric("Ingreso Promedio", f"S/ {ingreso_medio:,.2f}")
col2.metric("Crecimiento (2022-2025)", f"{crecimiento:+.1f}%")
col3.metric("Trabajadores en 2025", f"{total_trabajadores:,.0f} mil")
col4.metric("Sector Mejor Pagado", sector_top)

st.divider()

# 5. Gráficos interactivos
col_graf1, col_graf2 = st.columns(2)

with col_graf1:
    st.subheader("Evolución del Ingreso Promedio por Año")
    evolucion = df_filtrado.pivot_table(index="Anio", columns="Sector", values="Ingreso_Promedio", aggfunc="mean")
    st.line_chart(evolucion)

with col_graf2:
    st.subheader("Trabajadores por Sector (en miles)")
    trabajadores_sector = df_filtrado.groupby("Sector")["Trabajadores_Miles"].mean()
    st.bar_chart(trabajadores_sector)

# 6. Hallazgos clave automáticos
st.info(
    f"💡 **Conclusión del filtro actual:** El sector con mayor remuneración promedio es **{sector_top}**, "
    f"mientras que el ingreso promedio general registró una variación de **{crecimiento:+.1f}%** entre 2022 y 2025."
)

# 7. Tabla de datos y descarga
st.subheader("📋 Base de Datos Filtrada")
st.dataframe(df_filtrado, use_container_width=True)

csv_descarga = df_filtrado.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Descargar datos filtrados (CSV)",
    data=csv_descarga,
    file_name="reporte_empleo_filtrado.csv",
    mime="text/csv"
)