import json
import io
import time
from pathlib import Path
from datetime import datetime

import streamlit as st
from streamlit_quill import st_quill
from bs4 import BeautifulSoup
from htmldocx import HtmlToDocx
from docx import Document
from xhtml2pdf import pisa

# ---------------------------------------------------------------------------
# Config & storage paths
# ---------------------------------------------------------------------------
st.set_page_config(page_title="HanDoc", page_icon="📄", layout="wide")

DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)
DOC_FILE = DATA_DIR / "document.json"
VERSIONS_FILE = DATA_DIR / "versions.json"

INK = "#1F2A44"
ACCENT = "#2F7A6B"
PAPER = "#EDEAE2"
MUTED = "#6B7280"
BORDER = "#DDD8CC"

TOOLBAR = [
    [{"header": [1, 2, 3, False]}],
    ["bold", "italic", "underline", "strike"],
    [{"list": "ordered"}, {"list": "bullet"}],
    [{"align": []}],
    ["link", "image"],
    ["clean"],
]

# ---------------------------------------------------------------------------
# Persistence helpers
# ---------------------------------------------------------------------------
def load_document():
    if DOC_FILE.exists():
        try:
            return json.loads(DOC_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"title": "Untitled Document", "content": "", "updated_at": None}


def save_document(title: str, content: str):
    data = {"title": title, "content": content, "updated_at": time.time()}
    DOC_FILE.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


def load_versions():
    if VERSIONS_FILE.exists():
        try:
            return json.loads(VERSIONS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return []


def save_versions(versions):
    VERSIONS_FILE.write_text(json.dumps(versions, ensure_ascii=False), encoding="utf-8")


def word_count(html: str) -> int:
    text = BeautifulSoup(html or "", "html.parser").get_text(" ").strip()
    return len(text.split()) if text else 0


def fmt_time(ts):
    if not ts:
        return ""
    return datetime.fromtimestamp(ts).strftime("%d %b %Y, %H:%M")


def html_to_docx_bytes(title: str, html: str) -> bytes:
    document = Document()
    document.add_heading(title, level=0)
    converter = HtmlToDocx()
    converter.add_html_to_document(html or "<p></p>", document)
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def html_to_pdf_bytes(title: str, html: str) -> bytes:
    full_html = f"""
    <html><head><meta charset="utf-8"/>
    <style>
        body {{ font-family: Helvetica, Arial, sans-serif; font-size: 12pt; }}
        h1 {{ font-size: 20pt; }}
        h2 {{ font-size: 16pt; }}
        h3 {{ font-size: 13pt; }}
    </style></head>
    <body><h1>{title}</h1>{html or ""}</body></html>
    """
    buf = io.BytesIO()
    pisa.CreatePDF(io.StringIO(full_html), dest=buf)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Session state init (load once)
# ---------------------------------------------------------------------------
if "loaded" not in st.session_state:
    doc = load_document()
    st.session_state.title = doc["title"]
    st.session_state.content = doc["content"]
    st.session_state.last_saved_content = doc["content"]
    st.session_state.last_saved_title = doc["title"]
    st.session_state.updated_at = doc["updated_at"]
    st.session_state.versions = load_versions()
    st.session_state.editor_key = "editor_0"
    st.session_state.loaded = True

# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <style>
    .stApp {{ background-color: {PAPER}; }}
    .handoc-title {{
        font-family: Georgia, serif; font-weight: 700; font-size: 26px;
        color: {INK}; margin-bottom: 0;
    }}
    .handoc-status {{ color: {MUTED}; font-size: 13px; }}
    div[data-testid="stVerticalBlock"] .ql-editor {{
        min-height: 480px; font-size: 15.5px; line-height: 1.65; color: {INK};
    }}
    .block-container {{ padding-top: 2rem; }}
    section[data-testid="stSidebar"] {{ background-color: #fff; border-right: 1px solid {BORDER}; }}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar: document controls, versions, export
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 📄 HanDoc")

    if st.button("＋ Dokumen baru", use_container_width=True):
        st.session_state.title = "Untitled Document"
        st.session_state.content = ""
        st.session_state.editor_key = f"editor_{time.time()}"
        save_document(st.session_state.title, st.session_state.content)
        st.rerun()

    if st.button("🕓 Simpan versi ini", use_container_width=True):
        snap = {
            "id": str(time.time()),
            "title": st.session_state.title,
            "content": st.session_state.content,
            "created_at": time.time(),
        }
        st.session_state.versions = [snap] + st.session_state.versions[:19]
        save_versions(st.session_state.versions)
        st.toast("Versi disimpan")

    st.divider()
    st.markdown(f"**Riwayat versi** ({len(st.session_state.versions)})")

    if not st.session_state.versions:
        st.caption("Belum ada versi tersimpan.")
    else:
        for v in st.session_state.versions:
            with st.container(border=True):
                st.markdown(f"**{v['title'] or 'Untitled Document'}**")
                st.caption(fmt_time(v["created_at"]))
                c1, c2 = st.columns(2)
                if c1.button("Pulihkan", key=f"restore_{v['id']}", use_container_width=True):
                    st.session_state.title = v["title"]
                    st.session_state.content = v["content"]
                    st.session_state.editor_key = f"editor_{time.time()}"
                    save_document(v["title"], v["content"])
                    st.rerun()
                if c2.button("Hapus", key=f"del_{v['id']}", use_container_width=True):
                    st.session_state.versions = [
                        x for x in st.session_state.versions if x["id"] != v["id"]
                    ]
                    save_versions(st.session_state.versions)
                    st.rerun()

    st.divider()
    st.markdown("**Ekspor**")
    st.download_button(
        "⬇️ HTML",
        data=f"<html><head><meta charset='utf-8'><title>{st.session_state.title}</title></head>"
        f"<body>{st.session_state.content}</body></html>",
        file_name=f"{st.session_state.title}.html",
        mime="text/html",
        use_container_width=True,
    )
    st.download_button(
        "⬇️ Word (.docx)",
        data=html_to_docx_bytes(st.session_state.title, st.session_state.content),
        file_name=f"{st.session_state.title}.docx",
        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        use_container_width=True,
    )
    st.download_button(
        "⬇️ PDF",
        data=html_to_pdf_bytes(st.session_state.title, st.session_state.content),
        file_name=f"{st.session_state.title}.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

# ---------------------------------------------------------------------------
# Main area: title + editor
# ---------------------------------------------------------------------------
top_l, top_r = st.columns([3, 1])
with top_l:
    title = st.text_input(
        "Judul dokumen", value=st.session_state.title, label_visibility="collapsed"
    )
with top_r:
    status = "💾 Tersimpan" if st.session_state.updated_at else "Belum disimpan"
    st.markdown(
        f"<div class='handoc-status' style='text-align:right; padding-top:8px;'>"
        f"{status} · {fmt_time(st.session_state.updated_at)}</div>",
        unsafe_allow_html=True,
    )

content = st_quill(
    value=st.session_state.content,
    html=True,
    toolbar=TOOLBAR,
    key=st.session_state.editor_key,
    placeholder="Mulai menulis…",
)

# Sync + autosave whenever title or content changes
if content is not None:
    st.session_state.content = content
st.session_state.title = title

if (
    st.session_state.content != st.session_state.last_saved_content
    or st.session_state.title != st.session_state.last_saved_title
):
    save_document(st.session_state.title, st.session_state.content)
    st.session_state.last_saved_content = st.session_state.content
    st.session_state.last_saved_title = st.session_state.title
    st.session_state.updated_at = time.time()

st.caption(f"{word_count(st.session_state.content)} kata")
