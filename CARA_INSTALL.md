# Cara Install & Menjalankan LibFlow AI (Windows)

Panduan singkat menjalankan proyek **LibFlow AI — Perpustakaan Universitas Harkat Negeri** di laptop Windows.

## 1. Prasyarat
- **Python 3.11+** *(saat install, centang **Add python.exe to PATH**)*
- **`uv`** *(opsional tapi paling cepat)* — jalankan di PowerShell:
  ```powershell
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
  ```
  *(Tutup lalu buka ulang PowerShell setelah selesai.)*

## 2. Jalankan Proyek (Pilih Salah Satu)

### Opsi A — Pakai `uv` *(disarankan)*
```powershell
cd libflow-ai
copy .env.example .env      # buka .env lalu isi SUMOPOD_API_KEY
uv venv
uv pip install -e ".[dev]"
uv run python -m app.main
```

### Opsi B — Tanpa `uv` (pakai `pip`)
```powershell
cd libflow-ai
copy .env.example .env      # buka .env lalu isi SUMOPOD_API_KEY
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m app.main
```

> **Jika muncul error *execution policy* saat `Activate.ps1`:**
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

## 3. Buka di Browser
Akses **`http://127.0.0.1:8000`**. Database SQLite & data awal dibuat otomatis saat pertama kali menyala.

## 4. Isi File `.env`
```env
SUMOPOD_BASE_URL=https://ai.sumopod.com/v1
SUMOPOD_API_KEY=<api-key-sumopod-anda>
DEEPSEEK_MODEL=deepseek-v4.1-flash-1017
APP_HOST=127.0.0.1
APP_PORT=8000
```

## 5. Akses Bersama di Kelas (Opsional)
Jalankan server agar bisa dibuka dari laptop/HP mahasiswa pada Wi-Fi yang sama:
```powershell
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Cek alamat IP dengan `ipconfig`, lalu bagikan `http://<IPv4-laptop>:8000`.

## 6. Cara Menjalankan di Linux / macOS

### Prasyarat
- **Python 3.11+**
- **`uv`** *(disarankan)*:
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  ```

### Opsi A — Pakai `uv` *(paling cepat)*
```bash
cd libflow-ai
cp .env.example .env      # lalu isi SUMOPOD_API_KEY
uv venv
uv pip install -e ".[dev]"
uv run python -m app.main
```

### Opsi B — Tanpa `uv` (pakai `pip`)
```bash
cd libflow-ai
cp .env.example .env      # lalu isi SUMOPOD_API_KEY
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m app.main
```

Buka **`http://127.0.0.1:8000`** di browser.

### Akses Bersama di Kelas (LAN)
```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
```
Cek IP lokal dengan `hostname -I` (Linux), lalu bagikan `http://<IP-laptop>:8000`.
