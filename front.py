# front.py

import streamlit as st
import requests

API_URL = "http://backend:8000"

st.set_page_config(page_title="Food Nutrition Assistant")
st.title("🍎 Food Nutrition Assistant")

# session state
if "state_id" not in st.session_state:
    st.session_state.state_id = None
if "result" not in st.session_state:
    st.session_state.result = None
if "options" not in st.session_state:
    st.session_state.options = None

# inputs
uploaded = st.file_uploader("Upload food image", type=["jpg", "jpeg", "png"])
text_input = st.text_input("Or enter food name")

# analyze button
if (uploaded or text_input) and st.button("Analyze"):
    files = {"file": uploaded} if uploaded else None
    data = {"text": text_input} if text_input else None

    res = requests.post(
        f"{API_URL}/analyze-image",
        files=files,
        data=data
    )

    if res.status_code != 200:
        st.error("Backend error")
    else:
        response = res.json()

        if response.get("status") == "need_confirmation":
            st.session_state.state_id = response["state_id"]
            st.session_state.options = response["options"]
            st.session_state.result = None
        elif response.get("status") == "done":
            st.session_state.result = response
            st.session_state.options = None
        else:
            st.error(response.get("message", "Unknown error"))

# 🔥 ask user (if ambiguous)
if st.session_state.options:
    st.subheader("Which food is correct?")

    selected = st.radio("Choose one:", st.session_state.options)

    if st.button("Confirm Selection"):
        res = requests.post(
            f"{API_URL}/confirm-food",
            json={
                "state_id": st.session_state.state_id,
                "food": selected
            }
        )

        if res.status_code != 200:
            st.error("Error confirming food")
        else:
            response = res.json()

            if response.get("status") == "done":
                st.session_state.result = response
                st.session_state.options = None
            else:
                st.error(response.get("message", "Error"))

# 🔥 final result
if st.session_state.result:
    r = st.session_state.result

    if r.get("status") == "done":
        st.success(f"Food: {r.get('food', 'N/A')}")

        st.subheader("Nutrition")
        nutrition = r.get("nutrition", {})
        for k, v in nutrition.items():
            st.write(f"**{k}**: {v}")

        st.subheader("Explanation & Recipe Ideas")
        st.write(r.get("explanation", "No explanation available"))

    else:
        st.error(r.get("message", "Something went wrong"))