import tempfile, os
import streamlit as st
from documind.rag import DocuMind

st.set_page_config(page_title="DocuMind", page_icon="📄")
st.title("📄 DocuMind")
st.caption("Ask questions about your PDF / Word documents. Answers cite document and page.")

if "dm" not in st.session_state:
    st.session_state.dm = DocuMind()
    st.session_state.msgs = []
    st.session_state.done = set()

with st.sidebar:
    files = st.file_uploader("Upload documents", type=["pdf", "docx"],
                             accept_multiple_files=True)
    for f in files or []:
        if f.name in st.session_state.done:
            continue
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, f.name)
            open(p, "wb").write(f.getbuffer())
            with st.spinner(f"Indexing {f.name}..."):
                n = st.session_state.dm.add_document(p)
        st.session_state.done.add(f.name)
        st.success(f"{f.name}: {n} chunks indexed")

for role, text in st.session_state.msgs:
    st.chat_message(role).write(text)

if q := st.chat_input("Ask a question about your documents"):
    st.chat_message("user").write(q)
    with st.spinner("Thinking..."):
        res = st.session_state.dm.ask(q)
    src = "\n\n**Sources:** " + "; ".join(f"{s} (p. {p})" for s, p in res["sources"]) if res["sources"] else ""
    st.chat_message("assistant").write(res["answer"] + src)
    st.session_state.msgs += [("user", q), ("assistant", res["answer"] + src)]
