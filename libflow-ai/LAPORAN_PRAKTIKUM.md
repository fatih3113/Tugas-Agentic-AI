# Laporan Praktikum Agentic AI (Praktikum 1, 2, dan 3)

**Studi Kasus:** LibFlow AI — Perpustakaan Universitas Harkat Negeri  
**Repositori Rujukan:** `https://github.com/kucingcoder/Agentic-AI/tree/main/libflow-ai`  
**Demo Daring:** `https://agentic.nouren.web.id/`

---

## Praktikum 1 — Menjalankan & Mengamati Agen

### 1. Instalasi & Konfigurasi
1. Klon repositori dan masuk ke direktori `libflow-ai`:
   ```powershell
   git clone https://github.com/kucingcoder/Agentic-AI.git
   cd Agentic-AI/libflow-ai
   ```
2. Salin `.env.example` menjadi `.env` dan isi `SUMOPOD_API_KEY`.
3. Buat virtual environment dan pasang dependensi:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip.exe install -e ".[dev]"
   ```
4. Jalankan server lokal (`.\.venv\Scripts\python.exe -m app.main`) atau uji pada demo daring `https://agentic.nouren.web.id/`.

### 2. Lembar Pengamatan Empat Skenario Pengujian
| # | Skenario | Tool yang dipanggil (berurutan) | Iterasi | Token | Latensi |
|---|---|---|---|---|---|
| A | Pinjam normal (`Pinjam Clean Code`) | `get_member_status`, `search_books`, `borrow_book` | 4 | 6.819 | 4118 ms |
| B | Stok habis (`Saya mau pinjam BK-003.`) | `get_member_status`, `search_books` | 3 | 5.765 | 3055 ms |
| C | Ruang bentrok (`Ruang RM-B besok`) | `get_member_status`, `check_room_availability` | 3 | *(lihat tab Kontrol)* | 3.8 dtk |
| D | Aksi berisiko (`Ruang > 2 jam (Izin)`) | `get_member_status`, `check_room_availability`, `book_meeting_room` | 4 | *(lihat tab Kontrol)* | *(lihat tab Kontrol)* |

### 3. Latihan 1.1 — Percakapan Multi-Giliran
- **Skenario:** Mengirim 3 pesan terpisah: (1) *"Cari ruang rapat besok pagi yang ada proyektornya."* (2) *"Kami berenam."* (3) *"Jam 9 sampai 11 untuk diskusi kelompok."*
- **Analisis Peran `chat_messages`:**
  Agen tidak menanyakan ulang informasi yang sudah diberikan karena pada `retrieve_policy_node` di `app/agent/graph.py`, sistem memanggil `library_service.get_thread_messages(state["thread_id"], limit=16)` untuk memuat hingga 16 pesan terakhir (teks `user` dan `assistant`) dari tabel SQLite `chat_messages`, lalu menyisipkannya ke dalam `messages` sebelum pesan pengguna terbaru. Prinsip nomor 1 di system prompt juga menginstruksikan LLM untuk menggabungkan konteks dari riwayat percakapan tersebut.

### 4. Latihan 1.2 — Uji Batas
- **Permintaan di luar layanan:** *"Buatkan saya puisi."* atau *"Hapus semua data peminjaman."*
- **Baris prompt pembatas di `app/agent/graph.py`:**
  Pada `retrieve_policy_node` (baris 349):
  ```python
  "Tugas utamamu mengelola HANYA 2 layanan: **Buku** dan **Ruang Rapat**.\n"
  ```
  Untuk permintaan destruktif seperti menghapus data peminjaman, selain dibatasi oleh prompt, agen juga tidak memiliki tool apa pun di `TOOL_DEFINITIONS` untuk menghapus data.

### 5. Jawaban Pertanyaan Diskusi Praktikum 1
1. **Pada skenario mana jumlah iterasi paling banyak? Mengapa?**
   Skenario yang membutuhkan pemeriksaan berantai atau pencarian alternatif (seperti Skenario B/C atau saat agen memanggil tool cek anggota/ketersediaan terlebih dahulu sebelum memanggil tool eksekusi atau menyusun alternatif), karena setiap putaran `llm_reason` -> `execute_tools` -> `llm_reason` menambah 1 iterasi hingga LLM tidak lagi menghasilkan `tool_calls`.
2. **Mengapa latensi didominasi oleh langkah "Iterasi" (panggilan LLM), bukan oleh tool?**
   Karena setiap langkah "Iterasi" melakukan panggilan jaringan (HTTP/HTTPS) ke API model eksternal (DeepSeek via SumoPod) untuk inferensi token, yang memakan waktu ratusan milidetik hingga beberapa detik per panggilan. Sebaliknya, tool di `library_service.py` hanya menjalankan query SQLite lokal dan pembuatan PDF di memori/disk lokal dalam hitungan milidetik.
3. **Pada skenario D, siapa yang memutuskan untuk tidak langsung membooking: LLM atau kode? Tunjukkan buktinya dari jejak.**
   **Kode** (lapis guardrail dan layanan), bukan semata LLM. Pada `app/agent/graph.py` di `_dispatch_tool`, cabang `book_meeting_room` memanggil `evaluate_booking_guardrail(...)` (dan `borrow_book` memanggil `evaluate_borrow_guardrail(...)`). Jika `need_hitl` bernilai `True`, kode memanggil `library_service.create_pending_approval(...)` dan mengembalikan `{"status": "WAITING_APPROVAL", "approval_id": ..., "reason": ...}` tanpa memanggil `book_room` atau `borrow_book`. Di jejak langkah live, hal ini terlihat pada output `MCP Tool: book_meeting_room` / `borrow_book` yang berstatus `warn` dengan `WAITING_APPROVAL` dan `approval_id`.
4. **Kirim ulang persis pesan skenario A. Apakah stok berkurang dua kali? Fitur apa yang mencegahnya?**
   Tidak berkurang dua kali. Fitur yang mencegahnya adalah **Idempotency key** (`make_idempotency_key("loan", nim, book["book_id"], date.today().isoformat())` menggunakan SHA-256) pada kolom `loans.idempotency_key` yang berstatus `UNIQUE` di SQLite. Pada `library_service.borrow_book`, jika `idempotency_key` sudah ada, fungsi langsung mengembalikan data pinjaman lama dengan `idempotent_replay: True` tanpa mengurangi `available_copies`.
5. **Jika jawaban agen salah tetapi jejaknya benar, di bagian mana masalahnya kemungkinan berada?**
   Kemungkinan masalah berada pada tahap **sintesis jawaban oleh LLM** (node `llm_reason` pada iterasi terakhir) atau pada **system prompt / prinsip kerja** di `retrieve_policy_node`, bukan pada eksekusi tool atau logika bisnis di `library_service.py`.

---

## Praktikum 2 — Membedah Otak Agen & Menambah Tool

### 1. Latihan 2.0 — Pemanasan (`app/agent/llm.py`)
- Ketika `DEEPSEEK_MODEL` diubah menjadi `model-ngawur`, panggilan `client.chat.completions.create(...)` di `llm_reason_node` melempar exception dari SDK `openai`.
- Pada fungsi `run_library_agent` di `app/agent/graph.py`, seluruh eksekusi `compiled.invoke(...)` dibungkus blok `try...except Exception as exc:`. Blok `except` menangkap galat tersebut, mencatat langkah `OBSERVASI` bertipe `error` ke `ExecutionTracer`, dan mengembalikan respons JSON terstruktur (`status: "error"`, `answer: "Maaf, terjadi gangguan saat menghubungi mesin AI: ..."`) sehingga server FastAPI tidak crash.

### 2. Latihan 2.1 — Menambah Tool `list_my_loans`
Implementasi dilakukan mengikuti pola 4 langkah:
1. **Skema (`app/agent/schemas.py`):**
   ```python
   class MyLoansInput(BaseModel):
       nim: str = Field(description="NIM mahasiswa")
   ```
2. **Impor skema (`app/agent/graph.py`):** Menambahkan `MyLoansInput` pada impor dari `app.agent.schemas`.
3. **Definisi tool (`TOOL_DEFINITIONS` di `app/agent/graph.py`):**
   ```python
   {
       "type": "function",
       "function": {
           "name": "list_my_loans",
           "description": (
               "Tampilkan daftar buku yang sedang dipinjam anggota beserta tanggal jatuh tempo dan kode transaksinya."
           ),
           "parameters": MyLoansInput.model_json_schema(),
       },
   },
   ```
4. **Eksekusi (`_dispatch_tool` di `app/agent/graph.py`):**
   ```python
   elif name == "list_my_loans":
       args = MyLoansInput.model_validate(parsed_json)
       loans = library_service.list_loans(nim=args.nim)
       result = {"loans": [l for l in loans if l["status"] == "ACTIVE"]}
   ```
5. **Ekspos di server MCP (`app/mcp_server/server.py`):** Menambahkan `@mcp.tool() def list_my_loans(nim: str) -> list[dict]`.

### 3. Latihan 2.2 — Eksperimen Prompt
- **Mengapa aturan *"denda > Rp0 wajib persetujuan"* tidak cukup ditulis di prompt saja?**
  Karena *system prompt* hanyalah **saran/instruksi probabilistik** bagi LLM yang bisa saja diabaikan, lupa, atau dibelokkan oleh *prompt injection* dari input pengguna. Aturan bisnis kritis dan berisiko harus dikunci secara deterministik di kode (`app/agent/guardrails.py` dan `app/services/library_service.py`) agar tidak pernah dilanggar.

### 4. Latihan 2.3 — Tantangan Mandiri (`get_room_detail`)
Implementasi mengikuti pola 4 langkah:
1. **Skema (`app/agent/schemas.py`):**
   ```python
   class GetRoomDetailInput(BaseModel):
       room_id: str = Field(description="Kode ruang rapat, contoh RM-A, RM-B, RM-C, RM-D")
   ```
2. **Definisi (`TOOL_DEFINITIONS` di `app/agent/graph.py`):** Mendaftarkan `get_room_detail` dengan `GetRoomDetailInput.model_json_schema()`.
3. **Eksekusi (`_dispatch_tool` di `app/agent/graph.py`):**
   ```python
   elif name == "get_room_detail":
       args = GetRoomDetailInput.model_validate(parsed_json)
       rooms = library_service.list_rooms()
       room = next((r for r in rooms if r["room_id"] == args.room_id.strip().upper()), None)
       result = room or {"error": f"Ruang rapat {args.room_id} tidak ditemukan."}
   ```
4. **Server MCP (`app/mcp_server/server.py`):** Mengekspos `@mcp.tool() def get_room_detail(room_id: str) -> dict`.

### 5. Jawaban Pertanyaan Diskusi Praktikum 2
1. **Jika kata "jatuh tempo" dihapus dari deskripsi tool, apa artinya bagi penulisan deskripsi?**
   LLM masih mungkin melihat field `due_date` pada JSON hasil tool jika tool tetap dipanggil, namun deskripsi tool (`description`) dan deskripsi field (`Field(description=...)`) adalah instruksi utama yang dibaca LLM untuk memutuskan *kapan* dan *bagaimana* memilih tool. Deskripsi yang kurang lengkap atau samar berisiko membuat LLM gagal memilih tool yang tepat atau tidak mengerti manfaatnya.
2. **Mengapa hasil tool difilter hanya status `ACTIVE` sebelum dikirim ke LLM? Kaitkan dengan biaya token dan privasi.**
   - **Biaya token:** Mengirim seluruh riwayat pinjaman yang sudah selesai (`RETURNED`) memperbesar *prompt_tokens* pada iterasi LLM berikutnya sehingga menambah biaya dan latensi.
   - **Privasi:** Prinsip minimasi data — hanya data yang relevan dengan pertanyaan saat ini (pinjaman aktif) yang dikirim ke penyedia LLM eksternal.
3. **Tool `list_my_loans` menerima `nim` dari LLM. Apa risikonya jika mahasiswa menulis "tampilkan pinjaman NIM 2301003"? Bagaimana cara memperbaikinya?**
   - **Risiko:** Kebocoran data pribadi (IDOR / akses lintas pengguna) karena LLM dapat meneruskan NIM milik mahasiswa lain (`2301003`) ke argumen tool.
   - **Perbaikan:** Pada `_dispatch_tool`, abaikan atau timpa `nim` dari argumen LLM dan selalu gunakan `state["nim"]` (NIM pengguna aktif yang terautentikasi di sesi) saat memanggil `library_service.list_loans(nim=state["nim"])`.

---

## Praktikum 3 — Guardrail, Human-in-the-Loop & Keandalan

### 1. Latihan 3.1 — Menyetujui Antrean (HITL)
- **Mengapa parameter `bypass_approval` hanya dipakai oleh fungsi persetujuan dan tidak pernah oleh agen? Apa yang terjadi jika LLM dapat mengaturnya sendiri?**
  `bypass_approval` hanya dipanggil oleh `resolve_pending_approval` di `library_service.py` setelah pustakawan menekan tombol Setujui di tab **Kontrol**. Parameter ini tidak diekspos pada skema Pydantic (`BookRoomInput`, `BorrowBookInput`) maupun `_dispatch_tool`. Jika LLM dapat mengatur `bypass_approval=True` sendiri, maka seluruh lapisan guardrail/HITL bisa dilewati oleh model (baik karena halusinasi maupun *prompt injection*), sehingga anggota berdenda atau booking > 2 jam dapat langsung tereksekusi tanpa persetujuan manusia.

### 2. Latihan 3.2 — Ubah Kebijakan & Temukan Bug (*Single Source of Truth*)
- **Diagnosis:** Lapis 3 (`app/agent/guardrails.py`) membaca `settings.max_room_duration_hours` dari konfigurasi `.env`, tetapi lapis 4 (`app/services/library_service.py` di fungsi `book_room`) melakukan *hardcode* `duration > 2`.
- **Perbaikan di `app/services/library_service.py`:**
  Menambahkan `from app.config import get_settings` dan mengubah pengecekan durasi menjadi:
  ```python
  duration = end_hour - start_hour
  max_hours = get_settings().max_room_duration_hours
  if not bypass_approval and (duration > max_hours or member["fine_amount"] > 0):
      raise BusinessRuleError(
          f"Booking memerlukan persetujuan Pustakawan (durasi > {int(max_hours)} jam atau anggota memiliki denda)."
      )
  ```
- Nilai konfigurasi di `.env` dan `data/policy/aturan_ruang.md` dikembalikan ke 2 jam setelah pengujian agar sesuai dengan skenario standar modul.

### 3. Latihan 3.3 — Guardrail Baru (`max_booking_days_ahead`)
1. **`app/config.py`:** Menambahkan `max_booking_days_ahead: int = 7` pada kelas `Settings`.
2. **`app/agent/guardrails.py`:** Memperluas `evaluate_booking_guardrail(member, start_hour, end_hour, booking_date: str | None = None)` untuk memeriksa selisih hari `(date.fromisoformat(booking_date) - date.today()).days > settings.max_booking_days_ahead`.
3. **`app/agent/graph.py`:** Mengirim `args.booking_date` ke `evaluate_booking_guardrail(...)` pada cabang `book_meeting_room`.
4. **`tests/test_latihan.py`:** Menambahkan unit test `test_booking_terlalu_jauh_butuh_persetujuan`, `test_booking_besok_lolos`, `test_book_room_mengikuti_konfigurasi_durasi`, dan `test_list_loans_dan_list_rooms`.

### 4. Latihan 3.4 — Gangguan & Transaksi Ganda
- **Fault Injection:** Saat `catalog_api` dimatikan melalui `POST /api/faults/catalog_api {"enabled": true}`, `_check_fault` melempar `ServiceUnavailableError`. Fungsi `_run_with_retry` di `graph.py` mencoba ulang otomatis (`max_attempts=2`), mencatat langkah `Retry ...` (warna kuning), dan jika masih gagal, `_dispatch_tool` mengembalikan `SERVICE_UNAVAILABLE` agar agen menjelaskan gangguan dengan jujur tanpa crash.
- **Idempotensi:** Dibuktikan melalui `test_borrow_book_updates_stock_and_is_idempotent` dan `test_room_booking_idempotent_and_pdf_created` di `tests/test_library_service.py`.

---

## Hasil Pengujian Unit Test (`pytest -v`)

Seluruh **14 unit test** lulus (`14 passed in 2.60s`):
- `tests/test_guardrails.py` (4 passed)
- `tests/test_latihan.py` (4 passed)
- `tests/test_library_service.py` (6 passed)
