# Ringkasan Kode Penting — LibFlow AI

Panduan singkat **4 titik kode inti** untuk ditampilkan sekilas di kelas 2 SKS (fokus utama tetap pada *tech stack* dan alur kerja agen, bukan baris per baris kode).

## 1. Koneksi Model (OpenAI-Compatible) — `libflow-ai/app/agent/llm.py`
Menghubungkan agen ke **DeepSeek via SumoPod** memakai SDK `openai` standar. Cukup ubah `.env` jika ingin ganti model/provider.

```python
return OpenAI(
    api_key=settings.sumopod_api_key,
    base_url=settings.sumopod_base_url,  # https://ai.sumopod.com/v1
)
```

## 2. Daftar Kemampuan / Tools (MCP) — `libflow-ai/app/mcp_server/server.py`
Setiap aksi perpustakaan diekspos sebagai tool **Model Context Protocol (MCP)** sehingga bisa dipakai oleh agen ini maupun klien MCP lain.

- `search_books` & `suggest_alternative_books`
- `get_member_status`, `borrow_book`, `renew_book_loan`
- `check_room_availability` & `book_meeting_room`

## 3. Otak Siklus Otonom & Memori — `libflow-ai/app/agent/graph.py`
Mengimplementasikan siklus **Tujuan → Rencana → Aksi → Observasi** di atas **LangGraph `StateGraph`**:

```python
graph.add_node("retrieve_policy", retrieve_policy_node)  # BM25 RAG + Memori SQLite
graph.add_node("llm_reason", llm_reason_node)            # DeepSeek pilih tool / jawab
graph.add_node("execute_tools", execute_tools_node)      # Validasi Pydantic + eksekusi
```

- **Memori**: `get_thread_messages()` memuat 16 pesan terakhir dari tabel SQLite `chat_messages`.
- **Live Checklist**: callback `on_event` mengirim setiap langkah ke browser lewat SSE (`/api/agent/chat/stream`).

## 4. Guardrail / Human-in-the-Loop — `libflow-ai/app/agent/guardrails.py`
Memastikan agen **tidak bertindak nekat** pada kasus berisiko:
- Anggota punya tunggakan denda (`> Rp0`) → masuk antrian **Persetujuan Pustakawan**.
- Booking ruang rapat `> 2 jam` → masuk antrian **Persetujuan Pustakawan**.
- Aksi ganda dicegah lewat **idempotency key** di `library_service.py`.

## Output Nyata
- **PDF Bukti Resmi** (logo UHN + TTD Kaprodi `Dyah Apriliani, S.T., M.Kom.`): `libflow-ai/app/services/pdf_service.py`.
- **Ubah aturan bisnis** cukup edit file Markdown di `libflow-ai/data/policy/`.
