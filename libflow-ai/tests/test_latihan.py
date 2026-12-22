from datetime import date, timedelta
from pathlib import Path
from app.agent.guardrails import evaluate_booking_guardrail as cek
from app.db.seed import seed_db
from app.services import library_service

RAKA = {"nim": "2301001", "name": "Raka", "fine_amount": 0}


def test_booking_terlalu_jauh_butuh_persetujuan():
    jauh = (date.today() + timedelta(days=10)).isoformat()
    need, reason = cek(RAKA, 9, 11, jauh)
    assert need is True
    assert "hari ke depan" in reason


def test_booking_besok_lolos():
    besok = (date.today() + timedelta(days=1)).isoformat()
    need, _ = cek(RAKA, 9, 11, besok)
    assert need is False


def test_book_room_mengikuti_konfigurasi_durasi(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "test_durasi.db"
    pdf_dir = tmp_path / "pdfs"
    pdf_dir.mkdir()

    from app import config

    settings = config.get_settings()
    monkeypatch.setattr(settings, "database_path", str(db_file))
    monkeypatch.setattr(settings, "pdf_output_dir", str(pdf_dir))
    monkeypatch.setattr(settings, "max_room_duration_hours", 3.0)
    seed_db(db_file)

    besok = (date.today() + timedelta(days=1)).isoformat()
    res = library_service.book_room("2301001", "RM-A", besok, 9, 12, 4, "Rapat 3 jam", db_path=db_file)
    assert res["status"] == "CONFIRMED"


def test_list_loans_dan_list_rooms(tmp_path: Path, monkeypatch):
    db_file = tmp_path / "test_tools.db"
    pdf_dir = tmp_path / "pdfs"
    pdf_dir.mkdir()

    from app import config

    settings = config.get_settings()
    monkeypatch.setattr(settings, "database_path", str(db_file))
    monkeypatch.setattr(settings, "pdf_output_dir", str(pdf_dir))
    seed_db(db_file)

    active_nadia = [l for l in library_service.list_loans(nim="2301002", db_path=db_file) if l["status"] == "ACTIVE"]
    assert len(active_nadia) >= 1
    assert active_nadia[0]["book_id"] == "BK-003"

    rooms = library_service.list_rooms(db_path=db_file)
    rm_c = next((r for r in rooms if r["room_id"] == "RM-C"), None)
    assert rm_c is not None
    assert rm_c["capacity"] == 12
