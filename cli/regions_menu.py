# Author: Osman Nuri Akdeniz

"""Bölge (Regions) CRUD ve analitik raporları için CLI alt menüsü."""

from backend.analytics_regions import (
    get_regions_by_continent,
    get_regions_with_many_airports,
)
from backend.regions_manager import (
    get_regions_by_country,
    insert_region,
)
from cli.utils import (
    get_int_input,
    get_non_empty_input,
    pause,
    print_header,
)

CONTINENT_HINT = "AF, AN, AS, EU, NA, OC, SA"
MAX_ROWS = 20  # Uzun listelerde ekrana basılacak en fazla satır sayısı


def _fit(text, width: int) -> str:
    """Uzun metni tablo sütununa sığacak şekilde kısaltır (sadece ekran gösterimi için)."""
    text = str(text)
    return text if len(text) <= width else text[: width - 1] + "…"


def _print_count_line(total: int, label: str) -> None:
    """Bulunan kayıt sayısını, liste kısaltıldıysa bunu da belirterek yazar."""
    if total > MAX_ROWS:
        print(f"\nToplam {total} {label} bulundu (ilk {MAX_ROWS} gösteriliyor):")
    else:
        print(f"\nToplam {total} {label} bulundu:")


def _handle_regions_by_continent() -> None:
    """Kıta koduna göre bölgeleri, bağlı oldukları ülkeyle birlikte listeler (JOIN)."""
    continent = get_non_empty_input(f"Kıta Kodu ({CONTINENT_HINT}): ", uppercase=True)
    rows = get_regions_by_continent(continent)

    if not rows:
        print(f"\nℹ️  '{continent}' kıtasında bölge bulunamadı. Geçerli kıta kodları: {CONTINENT_HINT}")
        return

    _print_count_line(len(rows), "bölge")
    print(f"{'Kod':<7} | {'Bölge Adı':<35} | {'Ülke':<28}")
    print("-" * 76)
    for region_code, region_name, country_name in rows[:MAX_ROWS]:
        print(f"{region_code:<7} | {_fit(region_name, 35):<35} | {_fit(country_name, 28):<28}")


def _handle_big_regions() -> None:
    """Eşik değerinden fazla havalimanı bulunan büyük bölgeleri listeler (GROUP BY & HAVING)."""
    min_count = get_int_input(
        "Minimum havalimanı sayısı (varsayılan 100 için Enter): ",
        min_value=1,
        default=100,
    )
    rows = get_regions_with_many_airports(min_count)

    if not rows:
        print(f"\nℹ️  Havalimanı sayısı {min_count} değerini aşan bölge bulunamadı.")
        return

    _print_count_line(len(rows), "bölge")
    print(f"{'Kod':<7} | {'Bölge Adı':<30} | {'Ülke':<20} | {'Havalimanı':>10}")
    print("-" * 76)
    for region_code, region_name, country_name, total_airports in rows[:MAX_ROWS]:
        print(
            f"{region_code:<7} | {_fit(region_name, 30):<30} | "
            f"{_fit(country_name, 20):<20} | {total_airports:>10}"
        )


def _handle_regions_by_country() -> None:
    """Ülke koduna göre o ülkeye bağlı bölgeleri listeler (SELECT)."""
    country_code = get_non_empty_input("Ülke Kodu (2 harf, örn. TR): ", uppercase=True)
    rows = get_regions_by_country(country_code)

    if not rows:
        print(f"\nℹ️  '{country_code}' ülke koduna ait bölge bulunamadı.")
        return

    _print_count_line(len(rows), "bölge")
    print(f"{'ID':<6} | {'Kod':<7} | {'Yerel':<5} | {'Bölge Adı':<40} | {'Kıta':<4}")
    print("-" * 76)
    for region_id, code, local_code, name, continent, _iso_country in rows[:MAX_ROWS]:
        print(f"{region_id:<6} | {code:<7} | {local_code:<5} | {_fit(name, 40):<40} | {continent:<4}")


def _handle_insert_region() -> None:
    """Kullanıcıdan doğrulamalı veri alarak yeni bölge ekler (INSERT)."""
    print("\n--- Yeni Bölge Ekle ---")
    region_id = get_int_input("Bölge ID (benzersiz tam sayı, örn. 999999): ", min_value=1)
    code = get_non_empty_input("Bölge Kodu (örn. TR-TEST): ", uppercase=True)
    local_code = get_non_empty_input("Yerel Kod (örn. TEST): ", uppercase=True)
    name = get_non_empty_input("Bölge Adı: ")
    continent = get_non_empty_input(f"Kıta Kodu ({CONTINENT_HINT}): ", uppercase=True)
    iso_country = get_non_empty_input("Ülke Kodu (2 harf, örn. TR): ", uppercase=True)

    # Başarı veya hata mesajını (ör. ülke kodu yoksa foreign key hatası) backend fonksiyonu basar
    insert_region(region_id, code, local_code, name, continent, iso_country)


def regions_menu() -> None:
    """Bölge alt menüsü ana döngüsü."""
    while True:
        print_header("🗺️  BÖLGE İŞLEMLERİ (REGIONS)")
        print("1. Kıtadaki Bölgeleri Listele (JOIN)")
        print("2. Büyük Bölgeleri Listele (GROUP BY & HAVING)")
        print("3. Ülkeye Göre Bölgeleri Listele (SELECT)")
        print("4. Yeni Bölge Ekle (INSERT)")
        print("0. Ana Menüye Dön")
        print("-" * 55)

        choice = get_int_input("Seçiminiz (0-4): ", min_value=0, max_value=4)

        if choice == 0:
            break
        elif choice == 1:
            _handle_regions_by_continent()
            pause()
        elif choice == 2:
            _handle_big_regions()
            pause()
        elif choice == 3:
            _handle_regions_by_country()
            pause()
        elif choice == 4:
            _handle_insert_region()
            pause()


# Bağımsız test için: python -m cli.regions_menu
if __name__ == "__main__":
    regions_menu()
