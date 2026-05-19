# DataProc-Pipeline

> Lightweight ETL pipeline for Data Processing 

## Fitur
- Ekstraksi dari Google Sheets atau CSV
- Transformasi data sederhana (validasi, pembersihan, mapping)
- Load hasil ke format/output yang bisa diadaptasi
- Unit tests untuk `extract`, `transform`, `load`

## Persyaratan
- Python 3.8+
- Dependencies tercantum di `requirements.txt`

## Setup
1. Buat virtual environment dan pasang dependensi:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

2. Tempatkan kredensial Google Sheets (jika dipakai) di `google-sheets-api.json`.

## Menjalankan
- Jalankan pipeline utama:

```bash
python main.py
```

## Menjalankan test

```bash
pytest -q
```

## Struktur proyek
- `main.py` — entrypoint sederhana
- `utils/extract.py`, `utils/transform.py`, `utils/load.py` — modul ETL
- `products.csv`, `submission.txt` — contoh sumber data
- `tests/` — unit tests

## Kontribusi
- Fork repo ini, buat branch fitur, buat PR. Tuliskan deskripsi perubahan.

## Lisensi
- Pilih lisensi yang sesuai sebelum mem-publish (mis. MIT).
