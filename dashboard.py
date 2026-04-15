import streamlit as st
import sqlite3
import pandas as pd

st.set_page_config(page_title="Tracker de Amazon", layout="wide")

st.title("📈 Monitor de Precios Inteligente")
st.markdown("Historial de precios extraídos de Amazon")

# Conectar a la base de datos
def cargar_datos():
    conn = sqlite3.connect("precios_amazon.db")
    df = pd.read_sql_query("SELECT fecha, precio, producto FROM historico", conn)
    conn.close()
    return df

df = cargar_datos()

if not df.empty:
    # Mostrar el nombre del producto (tomamos el último registrado)
    producto_nombre = df['producto'].iloc[-1]
    st.subheader(f"Producto: {producto_nombre}")

    # Crear dos columnas para métricas
    col1, col2 = st.columns(2)
    precio_actual = df['precio'].iloc[-1]
    precio_minimo = df['precio'].min()
    
    col1.metric("Precio Actual", f"${precio_actual}")
    col2.metric("Precio Mínimo Histórico", f"${precio_minimo}")

    # Dibujar la gráfica de líneas
    st.markdown("### Evolución del precio")
    st.line_chart(data=df, x='fecha', y='precio')
    
    # Mostrar la tabla de datos
    st.markdown("### Registros en la base de datos")
    st.dataframe(df, use_container_width=True)
else:
    st.warning("No hay datos en la base de datos todavía.")