# Background Remover AI

Aplikasi web untuk menghapus background gambar secara otomatis menggunakan AI
(model BRIA RMBG 2.0 via [rembg](https://github.com/danielgatis/rembg)),
dibangun dengan Streamlit.

## Fitur

- Upload gambar (PNG, JPG, JPEG, WEBP) lalu hapus background dengan satu klik
- Efek scanner saat proses berjalan, lalu pembanding sebelum/sesudah
  dengan garis yang bisa digeser
- Dark/light mode dengan toggle di navbar (tersimpan di browser)
- Download hasil sebagai PNG transparan
- Gambar besar otomatis diperkecil (maks. 2048 px) sebelum diproses
- Hasil di-cache: gambar yang sama tidak diproses dua kali
- Tanpa database — gambar diproses di memori dan tidak disimpan

## Menjalankan Secara Lokal

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
streamlit run app.py
```

Catatan: run pertama membutuhkan internet karena model BRIA RMBG (~1 GB)
diunduh otomatis oleh rembg, kemudian disimpan di cache lokal
(`~/.rembg/models/`). Proses pertama juga butuh RAM cukup besar
(±3 GB saat inference).

## Deploy

1. Push repo ini ke GitHub (folder `venv/`, `output/`, dan model `*.onnx`
   sudah dikecualikan lewat `.gitignore`).
2. Buka [share.streamlit.io](https://share.streamlit.io), hubungkan repo,
   pilih `app.py` sebagai entry point, lalu deploy. Streamlit Community Cloud
   akan membaca `requirements.txt` secara otomatis. Jika diminta memilih
   versi Python, gunakan Python 3.12.
3. (Opsional) Custom domain: tambahkan CNAME di Cloudflare DNS menuju
   `<nama-app>.streamlit.app` dengan proxy **OFF** (DNS only).

Cloudflare Pages tidak dapat meng-host aplikasi ini karena Pages hanya untuk
situs statis, sedangkan Streamlit membutuhkan server Python. Cloudflare bisa
dipakai sebagai DNS/custom domain, atau via Cloudflare Tunnel jika aplikasi
dijalankan di mesin sendiri.

## Tech Stack

Python · Streamlit · rembg (BRIA RMBG 2.0) · Pillow
