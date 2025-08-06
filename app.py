import streamlit as st
import os
import pandas as pd
from dotenv import load_dotenv
import google.generativeai as genai

# Load API key
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

st.set_page_config(page_title="AI User Story Generator", layout="wide")
st.title("🧠 Gemini AI - User Story Generator")

tab1, tab2 = st.tabs(["📤 Upload or Enter Examples", "🧾 Generate User Story"])

# Shared example_prompt
example_prompt = ""

with tab1:
    st.header("📥 Provide Example User Stories")

    input_method = st.radio("Choose input method:", ["📁 Upload File", "⌨️ Enter Text"])

    if input_method == "📁 Upload File":
        uploaded_file = st.file_uploader("Upload Excel or CSV", type=["xlsx", "csv"])
        if uploaded_file:
            try:
                if uploaded_file.name.endswith(".xlsx"):
                    df = pd.read_excel(uploaded_file)
                else:
                    df = pd.read_csv(uploaded_file)

                st.success("✅ File uploaded successfully!")
                st.write("📊 Preview of uploaded user stories:")
                st.dataframe(df.head())

                for _, row in df.iterrows():
                    row_text = " | ".join(str(v) for v in row.values if pd.notna(v))
                    example_prompt += f"{row_text}\n\n"

            except Exception as e:
                st.error(f"❌ Error reading file: {e}")

    elif input_method == "⌨️ Enter Text":
        text_input = st.text_area(
            "Enter multiple example user stories (one per paragraph):",
            "As a user, I want to reset my password so I can regain access to my account.\n\nAs an admin, I want to export reports so I can share them with stakeholders."
        )
        if text_input:
            example_prompt += text_input.strip()

    # Save for Tab 2
    if example_prompt:
        st.session_state["example_prompt"] = example_prompt
        st.success("✅ Examples loaded successfully! You can now switch to Tab 2.")

with tab2:
    st.header("🧾 Generate a New User Story")
    default_prompt = "Generate a user story for a feature that allows users to change their email address."
    user_input = st.text_area("✍️ Describe the new requirement or feature", default_prompt, height=150)

    if st.button("🚀 Generate"):
        try:
            if "example_prompt" not in st.session_state:
                st.error("❌ Please upload or enter example user stories in Tab 1 first.")
            else:
                final_prompt = f"""Here are some example user stories:\n\n{st.session_state['example_prompt']}\n\nNow, based on the following requirement:\n\"{user_input}\"\nGenerate a new user story following the same structure."""

                model = genai.GenerativeModel(model_name="models/gemini-1.5-flash")
                response = model.generate_content(final_prompt)

                st.success("✅ User Story Generated!")
                st.text_area("🎯 Gemini Output", response.text, height=300)

        except Exception as e:
            st.error(f"❌ Gemini API error: {e}")
