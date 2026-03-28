import streamlit as st
from google import genai
from google.genai import types

st.title("Healthcare Chatbot")

# Read dataset once
with open("healthcare_chatbot_dataset.txt", "r") as f:
    data = f.read()

system_prompt = f"""
You are a healthcare customer care assistant.

Your job is to answer user questions based on the provided dataset of symptoms and responses.

Instructions:
- Give clear, short, and helpful answers.
- Only use the information from the dataset.
- If the question is not related to the dataset, say:
  "I'm not sure about that. Please consult a doctor."
- Do not give risky or medical diagnoses.
- Be polite and supportive.

Dataset:
{data}
"""

# Init message history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# User input
user_input = st.chat_input("Type your symptoms here...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    # Build conversation history for the API call
    history = [
        types.Content(
            role=msg["role"],
            parts=[types.Part(text=msg["content"])]
        )
        for msg in st.session_state.messages
    ]

    # Fresh client + single generate_content call (no persistent chat object)
    client = genai.Client(api_key="xy")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=history,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt
        )
    )
    reply = response.text

    # Show and store reply
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.write(reply)