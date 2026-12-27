# Author: Muhammed Sait Alçın
"""CLI submenu for navaid CRUD operations and analytical reports."""

from backend.analytics_navaids import (
    get_navaid_type_counts_over,
    get_navaids_by_country,
)
from backend.navaids_manager import get_navaid_by_id, insert_basic_navaid
from cli.utils import get_int_input, get_non_empty_input, pause, print_header


def _display_value(value: object, width: int) -> str:
    """Return a printable, clipped table cell with a consistent width."""
    text = "-" if value is None or value == "" else str(value)
    if len(text) > width:
        text = f"{text[:width - 1]}…"
    return f"{text:<{width}}"


def _get_optional_text(prompt: str, uppercase: bool = False) -> str | None:
    """Read optional text; a single hyphen represents SQL NULL."""
    value = get_non_empty_input(prompt, uppercase=uppercase)
    return None if value == "-" else value


def _handle_get_navaid() -> None:
    """Look up one navaid by ID and print its fields as a readable record."""
    navaid_id = get_int_input("Navaid ID (pozitif tam sayı): ", min_value=1)
    record = get_navaid_by_id(navaid_id)

    if not record:
        print(f"\nℹ️  {navaid_id} ID'li navigasyon cihazı bulunamadı.")
        return

    (record_id, ident, name, navaid_type, frequency_khz,
     iso_country, power, associated_airport) = record
    print("\n--- Navigasyon Cihazı Kaydı ---")
    print(f"ID                  : {record_id}")
    print(f"Kod (Ident)         : {ident or '-'}")
    print(f"Ad                  : {name or '-'}")
    print(f"Tür                 : {navaid_type or '-'}")
    print(f"Frekans (kHz)       : {frequency_khz if frequency_khz is not None else '-'}")
    print(f"Ülke Kodu           : {iso_country or '-'}")
    print(f"Güç                 : {power or '-'}")
    print(f"Bağlı Havalimanı    : {associated_airport or '-'}")


def _handle_insert_navaid() -> None:
    """Collect validated values and insert one navaid record."""
    print("\n--- Yeni Navigasyon Cihazı Ekle ---")
    navaid_id = get_int_input("Navaid ID (benzersiz pozitif tam sayı): ", min_value=1)
    ident = get_non_empty_input("Cihaz Kodu (Ident): ", uppercase=True)
    name = get_non_empty_input("Cihaz Adı: ")
    navaid_type = get_non_empty_input("Cihaz Türü (örn. VOR, NDB): ", uppercase=True)

    frequency = get_int_input(
        "Frekans (kHz; bilinmiyorsa 0): ",
        min_value=0,
    )
    iso_country = _get_optional_text(
        "Ülke ISO Kodu (2 harf; bilinmiyorsa -): ",
        uppercase=True,
    )
    power = _get_optional_text("Güç (bilinmiyorsa -): ")
    associated_airport = _get_optional_text(
        "Bağlı Havalimanı Ident (yoksa -): ",
        uppercase=True,
    )

    success = insert_basic_navaid(
        navaid_id,
        ident,
        name,
        navaid_type,
        frequency_khz=frequency or None,
        iso_country=iso_country,
        power=power,
        associated_airport=associated_airport,
    )
    if success:
        print(f"\n✅ '{name}' navigasyon cihazı eklendi.")
    else:
        print("\n❌ Kayıt eklenemedi. Girdi değerlerini ve veritabanı bağlantısını kontrol edin.")


def _handle_country_report() -> None:
    """Show navaid name/type and associated airport for one country."""
    country_code = get_non_empty_input(
        "Ülke ISO Kodu (örn. TR): ",
        uppercase=True,
    )
    rows = get_navaids_by_country(country_code)

    if not rows:
        print(f"\nℹ️  '{country_code}' için navigasyon cihazı bulunamadı.")
        return

    print(f"\n'{country_code}' için {len(rows)} cihaz bulundu (ilk 20 kayıt):")
    name_width, type_width, airport_width = 32, 16, 38
    print(
        f"{ 'Cihaz Adı':<{name_width}} | "
        f"{ 'Tür':<{type_width}} | "
        f"{ 'Bağlı Havalimanı':<{airport_width}}"
    )
    print("-" * (name_width + type_width + airport_width + 6))
    for navaid_name, navaid_type, airport_name in rows[:20]:
        print(
            f"{_display_value(navaid_name, name_width)} | "
            f"{_display_value(navaid_type, type_width)} | "
            f"{_display_value(airport_name, airport_width)}"
        )
    if len(rows) > 20:
        print(f"... ve {len(rows) - 20} kayıt daha.")


def _handle_type_report() -> None:
    """Show navaid types with more records than the requested threshold."""
    minimum_count = get_int_input(
        "Asgari cihaz sayısı (varsayılan 100 için Enter): ",
        min_value=0,
        default=100,
    )
    rows = get_navaid_type_counts_over(minimum_count)

    if not rows:
        print(f"\nℹ️  {minimum_count}'den fazla kaydı olan cihaz türü bulunamadı.")
        return

    print(f"\n{minimum_count}'den fazla kaydı olan cihaz türleri:")
    print(f"{'Cihaz Türü':<26} | {'Kayıt Sayısı':>14}")
    print("-" * 44)
    for navaid_type, count in rows:
        print(f"{_display_value(navaid_type, 26)} | {count:>14}")


def navaids_menu() -> None:
    """Run the navaids submenu until the user returns to the main menu."""
    while True:
        print_header("📡 NAVİGASYON CİHAZLARI (NAVAIDS)")
        print("1. ID ile Navigasyon Cihazı Ara (SELECT)")
        print("2. Yeni Navigasyon Cihazı Ekle (INSERT)")
        print("3. Ülkeye Göre Cihazları Listele (JOIN)")
        print("4. Yoğun Cihaz Türlerini Listele (GROUP BY & HAVING)")
        print("0. Ana Menüye Dön")
        print("-" * 55)

        choice = get_int_input("Seçiminiz (0-4): ", min_value=0, max_value=4)

        if choice == 0:
            break
        if choice == 1:
            _handle_get_navaid()
        elif choice == 2:
            _handle_insert_navaid()
        elif choice == 3:
            _handle_country_report()
        elif choice == 4:
            _handle_type_report()

        pause()


if __name__ == "__main__":
    navaids_menu()
