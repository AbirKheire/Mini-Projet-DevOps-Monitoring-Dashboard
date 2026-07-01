"""Streamlit dashboard for the DevOps Monitoring API."""
import time

import pandas as pd
import requests
import streamlit as st

API_URL = "http://localhost:8000"
API_KEY = "dev-secret-key"  #  API_KEY backend

st.set_page_config(page_title="DevOps Monitor", layout="wide")
st.title("DevOps Monitoring Dashboard")

tab_metrics, tab_servers = st.tabs(["Metrics", "Servers"])


@st.cache_data(ttl=2)
def fetch_metrics() -> dict:
    response = requests.get(f"{API_URL}/metrics", timeout=5)
    response.raise_for_status()
    return response.json()


@st.cache_data(ttl=5)
def fetch_servers() -> list[dict]:
    response = requests.get(f"{API_URL}/servers", timeout=5)
    response.raise_for_status()
    return response.json()



# Tab 1 - Metrics

with tab_metrics:
    if "history" not in st.session_state:
        st.session_state.history = []

    placeholder = st.empty()

    try:
        data = fetch_metrics()
    except requests.RequestException:
        st.error("Impossible de contacter l'API. Est-elle bien lancée sur http://localhost:8000 ?")
        st.stop()

    st.session_state.history.append(
        {"cpu_percent": data["cpu_percent"], "memory_percent": data["memory_percent"]}
    )
    st.session_state.history = st.session_state.history[-60:]

    with placeholder.container():
        col1, col2, col3 = st.columns(3)
        col1.metric("CPU", f"{data['cpu_percent']:.1f} %")
        col2.metric("Mémoire", f"{data['memory_percent']:.1f} %", f"{data['memory_used_gb']} GB")
        col3.metric("Disque", f"{data['disk_percent']:.1f} %")

        chart_df = pd.DataFrame(st.session_state.history)
        st.line_chart(chart_df)

    time.sleep(2)
    st.rerun()

# Tab 2 - Servers

with tab_servers:
    st.subheader("Serveurs enregistrés")

    try:
        server_list = fetch_servers()
    except requests.RequestException:
        server_list = []
        st.error("Impossible de contacter l'API.")

    STATUS_COLORS = {
        "UP": "background-color: #c6f6c6",
        "DEGRADED": "background-color: #ffe6a3",
        "DOWN": "background-color: #ffb3b3",
        "unknown": "background-color: #e0e0e0",
    }

    def highlight_status(status: str) -> str:
        return STATUS_COLORS.get(status, "")

    if server_list:
        df = pd.DataFrame(server_list)
        styled = df.style.applymap(highlight_status, subset=["status"])
        st.dataframe(styled, use_container_width=True)
    else:
        st.info("Aucun serveur enregistré pour le moment.")

    st.subheader("Ajouter un serveur")
    with st.form("new_server_form", clear_on_submit=True):
        name = st.text_input("Nom")
        host = st.text_input("Host", value="localhost")
        port = st.number_input("Port", min_value=1, max_value=65535, value=8000)
        submitted = st.form_submit_button("Ajouter")

        if submitted and name and host:
            try:
                resp = requests.post(
                    f"{API_URL}/servers",
                    json={"name": name, "host": host, "port": int(port)},
                    headers={"X-API-Key": API_KEY},
                    timeout=5,
                )
                if resp.status_code == 201:
                    st.success(f"Serveur '{name}' ajouté.")
                    st.cache_data.clear()
                else:
                    st.error(f"Échec de l'ajout : {resp.text}")
            except requests.RequestException:
                st.error("Impossible de contacter l'API.")

    st.subheader("Vérifier un serveur")
    if server_list:
        options = {f"{s['name']} ({s['id']})": s["id"] for s in server_list}
        choice = st.selectbox("Serveur", list(options.keys()))
        if st.button("Vérifier maintenant"):
            server_id = options[choice]
            try:
                resp = requests.post(f"{API_URL}/servers/{server_id}/check", timeout=5)
                if resp.status_code == 200:
                    st.success(f"Statut : {resp.json()['status']}")
                    st.cache_data.clear()
                else:
                    st.error("Échec de la vérification.")
            except requests.RequestException:
                st.error("Impossible de contacter l'API.")
    else:
        st.info("Ajoutez d'abord un serveur.")
