from datetime import date
from app.config import get_settings


def evaluate_borrow_guardrail(member: dict, book: dict) -> tuple[bool, str]:
    """Mengembalikan (perlu_approval, alasan)."""
    settings = get_settings()
    if member["fine_amount"] > settings.max_fine_auto_allow:
        return (
            True,
            f"Anggota {member['name']} ({member['nim']}) memiliki tunggakan denda Rp{member['fine_amount']:,}. Sesuai kebijakan, wajib persetujuan Pustakawan.",
        )
    if member.get("active_loans_count", 0) >= 3:
        return (
            True,
            f"Kuota pinjam anggota {member['name']} sudah mencapai batas maksimal 3 buku.",
        )
    return (False, "")


def evaluate_booking_guardrail(
    member: dict,
    start_hour: int,
    end_hour: int,
    booking_date: str | None = None,
) -> tuple[bool, str]:
    """Mengembalikan (perlu_approval, alasan)."""
    settings = get_settings()
    duration = end_hour - start_hour
    reasons: list[str] = []
    if duration > settings.max_room_duration_hours:
        reasons.append(
            f"Durasi booking ({duration} jam) melebihi batas otomatis {int(settings.max_room_duration_hours)} jam."
        )
    if member["fine_amount"] > settings.max_fine_auto_allow:
        reasons.append(
            f"Anggota memiliki tunggakan denda Rp{member['fine_amount']:,}."
        )
    if booking_date:
        hari = (date.fromisoformat(booking_date) - date.today()).days
        batas = settings.max_booking_days_ahead
        if hari > batas:
            reasons.append(
                f"Booking {hari} hari ke depan melebihi batas {batas} hari."
            )
    if reasons:
        return (True, " ".join(reasons) + " Wajib persetujuan Pustakawan (HITL).")
    return (False, "")
