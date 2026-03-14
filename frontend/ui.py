import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.set_page_config(page_title="DocuMind - RAG with Endee", page_icon="🧠")

st.title("🧠 DocuMind: Semantic Developer Assistant")
st.markdown("Powered by **Endee**, a high-performance vector database.")
st.markdown("---")

st.sidebar.header("1. Upload Knowledge")
st.sidebar.markdown("Add documents to your Endee Vector Database.")
uploaded_file = st.sidebar.file_uploader("Upload a text or markdown file", type=["txt", "md"])

if uploaded_file and st.sidebar.button("Ingest Document"):
    with st.spinner("Chunking, encoding, and saving to Endee..."):
        files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
        try:
            res = requests.post(f"{API_URL}/upload", files=files)
            if res.status_code == 200:
                st.sidebar.success(res.json().get("message", "Uploaded successfully!"))
            else:
                st.sidebar.error(f"Error: {res.text}")
        except Exception as e:
            st.sidebar.error(f"Backend API is offline: {e}")

st.header("2. Ask your Knowledge Base")
query = st.text_input("Enter your question...")

if query and st.button("Search Database"):
    with st.spinner("Searching Endee..."):
        try:
            res = requests.post(f"{API_URL}/ask", json={"query": query})
            if res.status_code == 200:
                data = res.json()
                st.success("Retrieval Complete")
                st.markdown("### Context Retrieved")
                st.info(data.get("answer", "No context returned"))
                
                st.markdown("### Source File(s)")
                for source in data.get("sources", []):
                    st.caption(f"📄 {source}")
            else:
                st.error(f"Error: {res.text}")
        except Exception as e:
            st.error(f"Backend API is offline: {e}")
