# Author: Umut Şener
"""Havalimanı Frekansları (airport_frequencies) CRUD ve analitik raporları için CLI alt menüsü."""

import math

from backend.airport_frequencies_manager import (
    get_frequencies_by_airport,
    insert_frequency,
)
from backend.analytics_frequencies import (
    get_airports_by_frequency_type,
    get_frequency_types_over_threshold,
)
from cli.utils import (
    get_int_input,
    get_non_empty_input,
    pause,
    print_header,
)


def _shorten(text, width: int) -> str:
    """Boş değerleri '-' yapar, uzun metni sütun genişliğine göre kısaltır."""
    text = "-" if text is None or str(text).strip() == "" else str(text).strip()
    return text if len(text) <= width else text[: width - 1] + "…"


def _format_mhz(value) -> str:
    """MHz değerini 3 basamaklı gösterir; boşsa '-' döndürür."""
    return "-" if value is None else f"{value:.3f}"


def _get_frequency_input(prompt: str) -> float:
    """Geçerli bir frekans (MHz) alana kadar sorar; virgül veya nokta kabul eder."""
    while True:
        raw = get_non_empty_input(prompt).replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            print("⚠️  Geçersiz giriş! Lütfen sayı girin (örn. 118.500).")
            continue
        if not math.isfinite(value) or value <= 0 or value > 9999.999:
            print("⚠️  Frekans 0'dan büyük olmalı ve 9999.999'u geçmemelidir.")
            continue
        return round(value, 3)


def _handle_airport_frequencies() -> None:
    """Bir havalimanına ait tüm frekansları listeler (SELECT)."""
    airport_ref = get_int_input(
        "Havalimanı ID (airport_ref, örn. 6528): ", min_value=1
    )
    rows = get_frequencies_by_airport(airport_ref)

    if not rows:
        print(f"\nℹ️  {airport_ref} ID'li havalimanına ait frekans kaydı bulunamadı.")
        return

    print(f"\n--- {rows[0][2]} Frekansları (Toplam {len(rows)}) ---")
    print(f"{'ID':>8} | {'Tip':<8} | {'Açıklama':<30} | {'MHz':>9}")
    print("-" * 64)
    for freq_id, _ref, _ident, freq_type, description, mhz in rows:
        print(
            f"{freq_id:>8} | {_shorten(freq_type, 8):<8} | "
            f"{_shorten(description, 30):<30} | {_format_mhz(mhz):>9}"
        )


def _handle_insert_frequency() -> None:
    """Kullanıcıdan doğrulamalı veri alarak yeni frekans ekler (INSERT)."""
    print("\n--- Yeni Frekans Ekle ---")
    freq_id = get_int_input("Frekans ID (benzersiz tam sayı, örn. 9999999): ", min_value=1)
    airport_ref = get_int_input(
        "Havalimanı ID (airport_ref, mevcut bir havalimanı olmalı): ", min_value=1
    )
    ident = get_non_empty_input("Havalimanı Kodu (örn. LTFM): ", uppercase=True)
    freq_type = get_non_empty_input("Frekans Tipi (örn. TWR, GND, ATIS): ", uppercase=True)
    description = get_non_empty_input("Açıklama (örn. Istanbul Tower): ")
    mhz = _get_frequency_input("Frekans (MHz, örn. 118.500): ")

    if insert_frequency(freq_id, airport_ref, ident, freq_type, description, mhz):
        print("\n✅ Frekans kaydı başarıyla eklendi.")
    else:
        print(
            "\n❌ Kayıt eklenemedi. Frekans ID'si zaten kullanılıyor olabilir "
            "veya havalimanı ID'si (airport_ref) geçersiz."
        )


def _handle_airports_by_type() -> None:
    """Belirli frekans tipine sahip havalimanlarını ülkeleriyle listeler (JOIN)."""
    freq_type = get_non_empty_input("Frekans Tipi (örn. TWR, GND, ATIS): ", uppercase=True)
    limit = get_int_input(
        "Kaç kayıt gösterilsin? (varsayılan 20 için Enter): ",
        min_value=1,
        max_value=500,
        default=20,
    )
    rows = get_airports_by_frequency_type(freq_type, limit)

    if not rows:
        print(f"\nℹ️  '{freq_type}' tipinde frekansı olan havalimanı bulunamadı.")
        return

    print(f"\n'{freq_type}' tipi için {len(rows)} kayıt gösteriliyor:")
    print(f"{'Havalimanı':<40} | {'MHz':>9} | {'Ülke':<25}")
    print("-" * 80)
    for airport_name, mhz, country_name in rows:
        print(
            f"{_shorten(airport_name, 40):<40} | {_format_mhz(mhz):>9} | "
            f"{_shorten(country_name, 25):<25}"
        )


def _handle_frequency_types() -> None:
    """Eşik değerinden fazla kaydı olan frekans tiplerini listeler (GROUP BY & HAVING)."""
    min_count = get_int_input(
        "Minimum kayıt sayısı (varsayılan 500 için Enter): ",
        min_value=1,
        default=500,
    )
    rows = get_frequency_types_over_threshold(min_count)

    if not rows:
        print(f"\nℹ️  {min_count}'den fazla kaydı olan frekans tipi bulunamadı.")
        return

    print(f"\n{min_count}'den fazla kaydı olan {len(rows)} frekans tipi:")
    print(f"{'Tip':<10} | {'Kayıt Sayısı':>12}")
    print("-" * 25)
    for freq_type, total in rows:
        print(f"{_shorten(freq_type, 10):<10} | {total:>12}")


def frequencies_menu() -> None:
    """Frekans alt menüsü ana döngüsü."""
    while True:
        print_header("📡 HAVALİMANI FREKANSLARI (AIRPORT FREQUENCIES)")
        print("1. Havalimanı Frekanslarını Getir (SELECT)")
        print("2. Yeni Frekans Ekle (INSERT)")
        print("3. Frekans Tipine Göre Havalimanları (JOIN)")
        print("4. Yoğun Frekans Tipleri (GROUP BY & HAVING)")
        print("0. Ana Menüye Dön")
        print("-" * 55)

        choice = get_int_input("Seçiminiz (0-4): ", min_value=0, max_value=4)

        if choice == 0:
            break
        elif choice == 1:
            _handle_airport_frequencies()
            pause()
        elif choice == 2:
            _handle_insert_frequency()
            pause()
        elif choice == 3:
            _handle_airports_by_type()
            pause()
        elif choice == 4:
            _handle_frequency_types()
            pause()


if __name__ == "__main__":
    frequencies_menu()
