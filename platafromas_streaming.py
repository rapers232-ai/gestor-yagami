import datetime
import json
import os
import streamlit as st

# Configuración de la página web interactiva
st.set_page_config(
    page_title="Gestor de Cuentas y Perfiles Streaming Yagami", layout="wide"
)

# Estilo para forzar el modo oscuro elegante
st.markdown(
    """
    <style>
    .stApp { background-color: #1e1e2e; color: #cdd6f4; }
    h1, h2, h3, label { color: #cdd6f4 !important; }
    </style>
""",
    unsafe_allow_html=True,
)

ARCHIVO_DATOS = "datos_streaming.json"


def cargar_datos():
    if os.path.exists(ARCHIVO_DATOS):
        try:
            with open(ARCHIVO_DATOS, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def guardar_datos(cuentas):
    with open(ARCHIVO_DATOS, "w", encoding="utf-8") as f:
        json.dump(cuentas, f, ensure_ascii=False, indent=4)


# Cargar base de datos
if "cuentas" not in st.session_state:
    st.session_state.cuentas = cargar_datos()

cuentas = st.session_state.cuentas

# TÍTULO CON TU NOMBRE
st.title("🎬 Gestor de Cuentas y Perfiles Streaming Yagami")

# --- DISEÑO EN COLUMNAS ---
col_izq, col_der = st.columns(2)

with col_izq:
    st.subheader("➕ Agregar Cuenta")
    correo = st.text_input("Correo Electrónico de la Cuenta")
    servicio = st.text_input("Servicio (ej: Netflix)")
    max_p = st.number_input("Cupos Máximos de Perfiles", min_value=1, value=5)

    if st.button("Guardar Cuenta", type="primary"):
        if correo and servicio:
            if correo not in cuentas:
                cuentas[correo] = {
                    "servicio": servicio,
                    "max_perfiles": int(max_p),
                    "perfiles": [],
                }
            else:
                cuentas[correo]["servicio"] = servicio
                cuentas[correo]["max_perfiles"] = int(max_p)
            guardar_datos(cuentas)
            st.success("Cuenta guardada con éxito.")
            st.rerun()
        else:
            st.error("Por favor completa los datos.")

    st.markdown("---")

    st.subheader("⚡ Añadir Perfil (30 Días)")
    if cuentas:
        cuenta_sel = st.selectbox(
            "Selecciona la Cuenta Destino", list(cuentas.keys())
        )
        nombre_p = st.text_input("Nombre del Perfil")

        if st.button("Asignar Perfil"):
            if nombre_p:
                cta = cuentas[cuenta_sel]
                if len(cta["perfiles"]) >= cta["max_perfiles"]:
                    st.error(
                        "❌ ¡ERROR! La cuenta está llena. No admite más perfiles."
                    )
                else:
                    hoy = datetime.date.today()
                    vencimiento = hoy + datetime.timedelta(days=30)
                    cta["perfiles"].append(
                        {
                            "nombre": nombre_p,
                            "inicio": hoy.strftime("%Y-%m-%d"),
                            "caducidad": vencimiento.strftime("%Y-%m-%d"),
                        }
                    )
                    guardar_datos(cuentas)
                    st.success(f"Perfil '{nombre_p}' asignado correctamente.")
                    st.rerun()
            else:
                st.error("Escribe el nombre del perfil.")
    else:
        st.info("Registra una cuenta primero.")

with col_der:
    st.subheader("📋 Estado Actual de las Cuentas")

    if not cuentas:
        st.info("No hay cuentas registradas.")
    else:
        for c_correo, c_datos in list(cuentas.items()):
            en_uso = len(c_datos["perfiles"])
            maximo = c_datos["max_perfiles"]

            # --- TU PALETA DE COLORES PERSONALIZADA ---
            if en_uso == 0:
                color_alerta = "#f9e2af"  # Amarillo si está vacía
                texto_alerta = "VACÍA"
                color_texto = "#11111b"  # Letras negras
            elif en_uso >= maximo:
                color_alerta = "#e74c3c"  # Rojo si está llena
                texto_alerta = "LLENA"
                color_texto = "#ffffff"  # Letras blancas
            else:
                color_alerta = "#11111b"  # Fondo Negro si está disponible
                texto_alerta = "DISPONIBLE"
                color_texto = "#f9e2af"  # Letras amarillas

            # Cajas modernas
            st.markdown(
                f"""
                <div style="background-color: {color_alerta}; padding: 12px; border-radius: 8px; margin-bottom: 10px; color: {color_texto}; border: 1px solid #313244;">
                    <span style="font-weight: bold; font-size: 16px;">{c_correo}</span> | 
                    <span>Servicio: <b>{c_datos['servicio']}</b></span> | 
                    <span>Cupos: <b>{en_uso}/{maximo}</b></span> | 
                    <span style="float: right; font-weight: bold; background: rgba(255,255,255,0.1); padding: 2px 8px; border-radius: 4px;">{texto_alerta}</span>
                </div>
            """,
                unsafe_allow_html=True,
            )

            # Lista organizada con botón de borrado de perfiles individuales
            if c_datos["perfiles"]:
                for idx, p in enumerate(c_datos["perfiles"]):
                    f_cad = datetime.datetime.strptime(
                        p["caducidad"], "%Y-%m-%d"
                    ).date()
                    restantes = (f_cad - datetime.date.today()).days
                    txt_restante = (
                        f"{restantes} días" if restantes >= 0 else "Expirado"
                    )

                    # Fila del perfil y su respectivo botón de eliminar al lado
                    col_p1, col_p2 = st.columns([4, 1])
                    with col_p1:
                        st.markdown(
                            f"➡️ **Perfil:** {p['nombre']} | **Inicio:** {p['inicio']} | **Vence:** {p['caducidad']} (*{txt_restante}*)"
                        )
                    with col_p2:
                        if st.button(
                            "🗑️ Borrar", key=f"del_p_{c_correo}_{idx}"
                        ):
                            c_datos["perfiles"].pop(idx)
                            guardar_datos(cuentas)
                            st.rerun()

            # Botón para borrar la cuenta por completo
            if st.button(f"❌ Eliminar Cuenta {c_correo}", key=f"del_{c_correo}"):
                del cuentas[c_correo]
                guardar_datos(cuentas)
                st.rerun()
            st.markdown("---")
