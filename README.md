# HanDoc (versi Streamlit)

Editor dokumen mirip Google Docs / MS Word, dibangun dengan Streamlit + streamlit-quill.

## Menjalankan secara lokal
```bash
pip install -r requirements.txt
streamlit run app.py
```
Buka `http://localhost:8501`.

## Fitur
- Editor rich-text (bold, italic, underline, heading, list, perataan, tautan, gambar) via `streamlit-quill`
- Autosave ke file lokal `data/document.json` setiap ada perubahan
- Riwayat versi (simpan, pulihkan, hapus) di `data/versions.json`
- Ekspor ke HTML, Word (`.docx`), dan PDF — semua pure-Python, tanpa perlu install software tambahan di server

## Push ke GitHub
```bash
git init
git add .
git commit -m "Initial commit: HanDoc (Streamlit)"
git branch -M main
git remote add origin https://github.com/USERNAME/handoc-streamlit.git
git push -u origin main
```

## Deploy ke Streamlit Community Cloud
1. Push repo ini ke GitHub (langkah di atas).
2. Buka share.streamlit.io → "New app" → pilih repo ini → file utama `app.py`.
3. Deploy.

## Batasan penting
- **Penyimpanan file lokal bersifat sementara di cloud.** Streamlit Community Cloud me-restart/reset filesystem saat aplikasi tidur atau di-redeploy, jadi `data/document.json` bisa hilang. Untuk pemakaian serius, ganti penyimpanan ke database (mis. Supabase, SQLite + volume persisten, atau Google Sheets API).
- **Belum ada real-time collaboration.** Streamlit pada dasarnya single-session per browser tab; kolaborasi multi-user real-time butuh arsitektur berbeda (WebSocket + state bersama di backend).
- **Belum ada akun/login** — semua orang yang membuka app melihat dokumen & riwayat yang sama (karena disimpan di file server, bukan per pengguna). Kalau perlu multi-user terpisah, tambahkan autentikasi (`streamlit-authenticator`) dan pisahkan penyimpanan per user.
- Toolbar quill sudah dikonfigurasi mirip Word (lihat variabel `TOOLBAR` di `app.py`) — bisa ditambah/kurangi sesuai kebutuhan.

## Struktur proyek
```
handoc-streamlit/
├── app.py            # seluruh aplikasi
├── requirements.txt
├── README.md
└── data/             # dibuat otomatis saat pertama jalan (jangan commit isinya)
```
