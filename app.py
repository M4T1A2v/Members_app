import streamlit as st
import json
import os
import pandas as pd
import matplotlib.pyplot as plt
# streamlit run Miem_5.py

# ---------------- CONFIGURACIÓN ----------------
DATA_FOLDER = "datos"
SUCURSALES_FILE = os.path.join(DATA_FOLDER, "datos.json")
CODIGOS_FILE = os.path.join(DATA_FOLDER, "codigos.json")

os.makedirs(DATA_FOLDER, exist_ok=True)

# ---------------- FUNCIONES DE ARCHIVO ----------------
def cargar_json(path, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return default

def guardar_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
    except OSError as e:
        st.error(f"Error guardando {path}: {e}")

# ---------------- DATOS ----------------
def cargar_sucursales():
    return cargar_json(SUCURSALES_FILE, [])

def guardar_sucursales(sucursales):
    guardar_json(SUCURSALES_FILE, sucursales)

def cargar_codigos():
    return cargar_json(CODIGOS_FILE, ["0031"])

def guardar_codigos(codigos):
    guardar_json(CODIGOS_FILE, codigos)

# ---------------- UI FUNCIONES ----------------
def mostrar_sucursal(sucursal):
    st.subheader(f"{sucursal['nombre']} - {sucursal['ubicacion']}")
    st.write(f"Código: {sucursal['codigo']}")
    st.write(f"Miembros: {len(sucursal['miembros'])}")
    if sucursal['miembros']:
        st.table(sucursal['miembros'])

def editar_miembros_ui(sucursal):
    st.write("### Editar miembros")
    for i, m in enumerate(sucursal["miembros"]):
        with st.expander(f"Miembro {i+1}: {m['nombre']} {m['apellido']}"):
            m["nombre"] = st.text_input(f"Nombre {i+1}", value=m["nombre"], key=f"nom_{i}")
            m["apellido"] = st.text_input(f"Apellido {i+1}", value=m["apellido"], key=f"ape_{i}")
            m["edad"] = st.text_input(f"Edad {i+1}", value=m["edad"], key=f"edad_{i}")
            m["ministerio"] = st.text_input(f"Ministerio {i+1}", value=m["ministerio"], key=f"min_{i}")
            if st.button(f"Eliminar miembro {i+1}", key=f"elim_{i}"):
                sucursal["miembros"].pop(i)
                guardar_sucursales(st.session_state.sucursales)
                st.rerun()
    st.write("#### Agregar nuevo miembro")
    nombre = st.text_input("Nombre nuevo miembro", key="nuevo_nom")
    apellido = st.text_input("Apellido nuevo miembro", key="nuevo_ape")
    edad = st.text_input("Edad nuevo miembro", key="nuevo_edad")
    ministerio = st.text_input("Ministerio nuevo miembro", key="nuevo_min")
    if st.button("Agregar miembro"):
        if nombre and apellido:
            sucursal["miembros"].append({"nombre": nombre, "apellido": apellido, "edad": edad, "ministerio": ministerio})
            guardar_sucursales(st.session_state.sucursales)
            st.success("Miembro agregado.")
            st.rerun()

def agregar_sucursal_ui():
    st.subheader("Agregar nueva sucursal")
    nombre = st.text_input("Nombre sucursal")
    ubicacion = st.text_input("Ubicación")
    codigo = st.text_input("Código")
    if st.button("Crear sucursal"):
        if nombre and ubicacion and codigo:
            st.session_state.sucursales.append({"nombre": nombre, "ubicacion": ubicacion, "codigo": codigo, "miembros": []})
            guardar_sucursales(st.session_state.sucursales)
            st.success("Sucursal creada.")
        else:
            st.warning("Completa todos los campos.")

def editar_sucursal_ui():
    sucursales = st.session_state.sucursales
    if not sucursales:
        st.warning("No hay sucursales.")
        return
    opciones = [s["nombre"] for s in sucursales]
    seleccion = st.selectbox("Selecciona sucursal para editar", opciones)
    suc = next(s for s in sucursales if s["nombre"] == seleccion)
    suc["nombre"] = st.text_input("Nombre", value=suc["nombre"])
    suc["ubicacion"] = st.text_input("Ubicación", value=suc["ubicacion"])
    suc["codigo"] = st.text_input("Código", value=suc["codigo"])
    if st.button("Guardar cambios"):
        guardar_sucursales(sucursales)
        st.success("Cambios guardados.")

def eliminar_sucursal_ui():
    sucursales = st.session_state.sucursales
    if not sucursales:
        st.warning("No hay sucursales.")
        return
    opciones = [s["nombre"] for s in sucursales]
    seleccion = st.selectbox("Selecciona sucursal para eliminar", opciones)
    if st.button("Eliminar"):
        st.session_state.sucursales = [s for s in sucursales if s["nombre"] != seleccion]
        guardar_sucursales(st.session_state.sucursales)
        st.success("Sucursal eliminada.")

# Hack para desactivar sugerencias de Chrome
st.markdown("""
    <script>
    const input = document.querySelector('input[type="password"]');
    if (input) {
        input.setAttribute('autocomplete', 'new-password');
        input.setAttribute('name', 'codigo_sucursal');
    }
    </script>
""", unsafe_allow_html=True)

def autenticar(codigo):
    if codigo == "0031":  # Nacional
        st.session_state.rol = "Nacional"
    elif any(s["codigo"] == codigo for s in st.session_state.sucursales):  # Local
        st.session_state.rol = "Local"
        st.session_state.sucursal_codigo = codigo
    else:
        st.error("Código inválido")


# ---------------- MAIN ----------------
def main():
    st.set_page_config(page_title="Sistema de Sucursales", layout="wide")

    if "sucursales" not in st.session_state:
        st.session_state.sucursales = cargar_sucursales()
    if "codigos" not in st.session_state:
        st.session_state.codigos = cargar_codigos()
    if "rol" not in st.session_state:
        st.session_state.rol = None
    if "sucursal_codigo" not in st.session_state:
        st.session_state.sucursal_codigo = None

    st.title("Sistema de Sucursales")

    # Si no está logueado
    if st.session_state.rol is None:
        codigo = st.text_input("Código de acceso", 
                                type="password", 
                                key="codigo_acceso", 
                                help="Ingrese su código para acceder", 
                                on_change=lambda: autenticar(st.session_state.codigo_acceso)  # <-- ejecuta al presionar Enter
                                )

        if st.button("Ingresar"):
            if codigo == "0031":  # Nacional
                st.session_state.rol = "Nacional"
            elif any(s["codigo"] == codigo for s in st.session_state.sucursales):  # Sucursal
                st.session_state.rol = "Local"
                st.session_state.sucursal_codigo = codigo
            else:
                st.error("Código inválido")
        return  # No seguir mostrando nada si no está logueado

    # Si ya está logueado
    if st.session_state.rol == "Nacional":
        st.success("Acceso nacional concedido")
        st.subheader("Lista de sucursales y códigos")
        for s in st.session_state.sucursales:
            st.write(f"{s['nombre']} - Código: {s['codigo']}")
        tab1, tab2, tab3, tab4 = st.tabs(["Agregar sucursal", "Editar sucursal", "Eliminar sucursal", "Editar miembros"])
        with tab1:
            agregar_sucursal_ui()
        with tab2:
            editar_sucursal_ui()
        with tab3:
            eliminar_sucursal_ui()
        with tab4:
            suc_opciones = [s["nombre"] for s in st.session_state.sucursales]
            suc_sel = st.selectbox("Selecciona sucursal", suc_opciones, key="seleccion_sucursal_nacional")
            suc_data = next(s for s in st.session_state.sucursales if s["nombre"] == suc_sel)
            mostrar_sucursal(suc_data)
            editar_miembros_ui(suc_data)
        mostrar_graficos()

    elif st.session_state.rol == "Local":
        suc = next(s for s in st.session_state.sucursales if s["codigo"] == st.session_state.sucursal_codigo)
        st.success(f"Acceso a sucursal: {suc['nombre']}")
        mostrar_sucursal(suc)
        editar_miembros_ui(suc)

    # Botón para cerrar sesión
    if st.button("Cerrar sesión"):
        st.session_state.rol = None
        st.session_state.sucursal_codigo = None



# ---------------- GRÁFICOS ----------------
def mostrar_graficos():
    sucursales = st.session_state.sucursales
    if not sucursales:
        st.warning("No hay datos para mostrar.")
        return

    df = pd.DataFrame([{"Sucursal": s["nombre"], "Miembros": len(s["miembros"])} for s in sucursales])
    st.write("### Comparación de miembros por sucursal")
    fig, ax = plt.subplots()
    ax.bar(df["Sucursal"], df["Miembros"], color="skyblue")
    ax.set_ylabel("Cantidad de miembros")
    ax.set_xlabel("Sucursal")
    ax.set_title("Miembros por sucursal")
    st.pyplot(fig)

    # Edades
    edades = []
    for s in sucursales:
        for m in s["miembros"]:
            try:
                edades.append(int(m["edad"]))
            except:
                pass
    if edades:
        st.write("### Distribución de edades")
        fig2, ax2 = plt.subplots()
        ax2.hist(edades, bins=range(min(edades), max(edades)+2), color="lightgreen", edgecolor="black")
        ax2.set_xlabel("Edad")
        ax2.set_ylabel("Cantidad de personas")
        st.pyplot(fig2)
    else:
        st.info("No hay datos de edades para graficar.")


if __name__ == "__main__":
    main()
