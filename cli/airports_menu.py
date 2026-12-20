# Author: Muhammed Abacı

"""Havalimanı (Airports) CRUD ve analitik raporları için CLI alt menüsü."""

from backend.airports_manager import (
    get_airport_by_ident,
    insert_basic_airport,
)
from backend.analytics_airports import (
    get_airport_location_details,
    get_countries_with_many_airports,
)
from cli.utils import (
    get_int_input,
    get_non_empty_input,
    pause,
    print_header,
)


def _handle_airport_location() -> None:
    """3 tablolu JOIN ile havalimanının ülke ve bölge detayını gösterir."""
    ident = get_non_empty_input("Havalimanı Kodu (örn. LTFM): ", uppercase=True)
    result = get_airport_location_details(ident)

    if not result:
        print(f"\nℹ️  '{ident}' koduna ait havalimanı lokasyon detayı bulunamadı.")
        return

    airport_name, airport_type, country_name, region_name = result
    print("\n--- Havalimanı Lokasyon Detayı ---")
    print(f"Havalimanı : {airport_name} ({airport_type})")
    print(f"Ülke       : {country_name}")
    print(f"Bölge      : {region_name}")


def _handle_busy_countries() -> None:
    """Eşik değerinden fazla havalimanına sahip ülkeleri listeler."""
    min_count = get_int_input(
        "Minimum havalimanı sayısı (varsayılan 50 için Enter): ",
        min_value=1,
        default=50,
    )
    rows = get_countries_with_many_airports(min_count)

    if not rows:
        print(f"\nℹ️  {min_count}'den fazla havalimanına sahip ülke bulunamadı.")
        return

    print(f"\nToplam {len(rows)} ülke bulundu (İlk 20 gösteriliyor):")
    print(f"{'Ülke':<35} | {'Havalimanı Sayısı':>17}")
    print("-" * 55)
    for country_name, total_airports in rows[:20]:
        print(f"{country_name:<35} | {total_airports:>17}")


def _handle_get_airport_by_ident() -> None:
    """Temel SELECT işlemiyle tek bir havalimanının ham kaydını getirir."""
    ident = get_non_empty_input("Aranacak Havalimanı Kodu (örn. LTFM): ", uppercase=True)
    record = get_airport_by_ident(ident)

    if not record:
        print(f"\nℹ️  '{ident}' kodlu havalimanı bulunamadı.")
        return

    airport_id, code, name, airport_type, iso_country = record
    print("\n--- Havalimanı Temel Kaydı ---")
    print(f"ID         : {airport_id}")
    print(f"Kod (Ident): {code}")
    print(f"İsim       : {name}")
    print(f"Tip        : {airport_type}")
    print(f"Ülke Kodu  : {iso_country}")


def _handle_insert_airport() -> None:
    """Kullanıcıdan doğrulamalı veri alarak yeni havalimanı ekler (INSERT)."""
    print("\n--- Yeni Havalimanı Ekle ---")
    airport_id = get_int_input("Havalimanı ID (benzersiz tam sayı, örn. 999999): ", min_value=1)
    ident = get_non_empty_input("Havalimanı Kodu (örn. TEST-01): ", uppercase=True)
    name = get_non_empty_input("Havalimanı Adı: ")
    airport_type = get_non_empty_input(
        "Havalimanı Tipi (örn. small_airport, medium_airport, large_airport): "
    ).lower()
    iso_country = get_non_empty_input("Ülke ISO Kodu (2 harf, örn. TR): ", uppercase=True)

    insert_basic_airport(airport_id, ident, name, airport_type, iso_country)


def airports_menu() -> None:
    """Havalimanı alt menüsü ana döngüsü."""
    while True:
        print_header("🛫 HAVALİMANI İŞLEMLERİ (AIRPORTS)")
        print("1. Havalimanı Lokasyon Detayı Getir (JOIN)")
        print("2. Yoğun Ülkeleri Listele (GROUP BY & HAVING)")
        print("3. Kod ile Havalimanı Ara (SELECT)")
        print("4. Yeni Havalimanı Ekle (INSERT)")
        print("0. Ana Menüye Dön")
        print("-" * 55)

        choice = get_int_input("Seçiminiz (0-4): ", min_value=0, max_value=4)

        if choice == 0:
            break
        elif choice == 1:
            _handle_airport_location()
            pause()
        elif choice == 2:
            _handle_busy_countries()
            pause()
        elif choice == 3:
            _handle_get_airport_by_ident()
            pause()
        elif choice == 4:
            _handle_insert_airport()
            pause()