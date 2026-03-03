import streamlit as st
import requests

API_ANALYZE = "http://127.0.0.1:8000/analyze"
API_LATEST = "http://127.0.0.1:8000/latest"

st.title("Hydroponic Cabbage AI Monitor")

st.divider()

output_placeholder = st.empty()

if st.button("Analyze"):

    with st.spinner("Requesting ESP32 and analyzing..."):

        response = requests.post(API_ANALYZE)

        if response.status_code == 200:
            result = response.json()

            st.subheader("Sensor Data")
            st.json(result["sensor_received"])

            output_placeholder.text_area(
                "LLM Analysis",
                result["analysis"],
                height=250
            )
        else:
            output_placeholder.text_area(
                "Error",
                response.text,
                height=200
            )