# ein-kleiner-test
This repo for final exam QA course.

File ini berisi 20 test case regression test.

## Instalasi

```bash
python -m venv .venv
source .venv/bin/activate
```

kemduian
```bash
pip install pytest selenium
```

atau

```bash
pip install -r reuquirement.txt
```

## Konfigurasi

Sesuaikan environment variable jika route aplikasi berbeda.

```bash
export BASE_URL="http://localhost:8000"
export AIR_PATH="/air-permeability"
export HISTORY_PATH="/history"
export LOGIN_PATH="/login"
export APP_USERNAME=""
export APP_PASSWORD=""
```

Jika aplikasi tidak membutuhkan login, kosongkan `APP_USERNAME` dan `APP_PASSWORD`.

## Menjalankan Test

```bash
pytest -v test_air_permeability_regression.py
```

## Daftar Test Case

- RT-001A: Akses halaman Air Permeability Test dengan user valid
- RT-001B: Akses halaman Air Permeability Test tanpa akses
- RT-002A: Input parameter valid
- RT-002B: Field wajib kosong
- RT-003A: Nilai numerik positif valid
- RT-003B: Nilai numerik nol atau negatif invalid
- RT-004A: Kalkulasi berhasil dengan data valid
- RT-004B: Kalkulasi tidak berjalan dengan data invalid
- RT-005A: Klasifikasi muncul setelah kalkulasi
- RT-005B: Klasifikasi tetap muncul pada nilai batas
- RT-006A: Status PASS/FAIL muncul jika specification target tersedia
- RT-006B: Kondisi tanpa specification target ditangani
- RT-007A: Hasil valid tersimpan ke history
- RT-007B: Data invalid tidak tersimpan ke history
- RT-008A: Export berhasil saat history berisi data
- RT-008B: Export ditolak saat history kosong
- RT-009A: Export konsisten dengan history
- RT-009B: Data tetap konsisten setelah reload
- RT-010A: History tidak berubah setelah data kalibrasi diperbarui
- RT-010B: Export lama tetap menggunakan data historis
