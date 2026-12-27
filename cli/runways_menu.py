# Author: Said Sezer

"""Pist (Runways) CRUD işlemleri ve analitik raporları için CLI alt menüsü."""

from backend.runways_manager import get_runways, get_runways_by_airport, add_runway
from backend.analytics_runways import (
    get_lighted_runways,
    get_surfaces_with_many_runways,
)
from cli.utils import get_int_input, get_non_empty_input, pause, print_header


def _print_table(headers, rows) -> None:
    """Sonuçları hizalı sütunlarda, eksik alanları '-' ile gösterir."""
    print(f"\nToplam {len(rows)} kayıt bulundu (İlk 20 gösteriliyor):")
    values = [
        ["-" if value is None else str(value) for value in row]
        for row in rows[:20]
    ]
    widths = [
        max(len(header), *(len(row[index]) for row in values))
        for index, header in enumerate(headers)
    ]
    print(" | ".join(header.ljust(width) for header, width in zip(headers, widths)))
    print("-" * (sum(widths) + 3 * (len(headers) - 1)))
    for row in values:
        print(" | ".join(value.ljust(width) for value, width in zip(row, widths)))


def _handle_lighted_runways() -> None:
    """Uzunluk eşiğini aşan aydınlatmalı pistleri havalimanı ve bölgesiyle gösterir."""
    min_length = get_int_input(
        "Minimum pist uzunluğu, feet (varsayılan 10000 için Enter): ",
        min_value=0,
        default=10000,
    )
    rows = get_lighted_runways(min_length)
    if not rows:
        print(f"\nℹ️  {min_length} feet üzerinde aydınlatmalı pist bulunamadı.")
        return
    _print_table(("Pist ID", "Havalimanı", "Bölge", "Yüzey", "Uzunluk (ft)"), rows)


def _handle_surfaces() -> None:
    """Eşiği aşan yüzey gruplarını önceki haftanın raporuyla gösterir."""
    min_count = get_int_input(
        "Minimum pist sayısı (varsayılan 1000 için Enter): ",
        min_value=0,
        default=1000,
    )
    rows = get_surfaces_with_many_runways(min_count)
    if not rows:
        print(f"\nℹ️  {min_count}'den fazla piste sahip yüzey tipi bulunamadı.")
        return
    _print_table(("Yüzey", "Pist Sayısı"), rows)


def _handle_get_runways() -> None:
    """Pistleri tüm kayıtlar arasından veya havalimanı ID'sine göre listeler."""
    airport_ref = get_int_input(
        "Havalimanı ID (tüm pistler için 0 veya Enter): ",
        min_value=0,
        max_value=2147483647,
        default=0,
    )
    if airport_ref:
        rows = get_runways_by_airport(airport_ref)
    else:
        limit = get_int_input(
            "Getirilecek pist sayısı (varsayılan 10 için Enter): ",
            min_value=1,
            default=10,
        )
        rows = get_runways(limit=limit)

    if not rows:
        print("\nℹ️  Arama ölçütlerine uygun pist bulunamadı.")
        return
    _print_table(
        ("Pist ID", "Havalimanı ID", "Kod", "Uzunluk (ft)", "Genişlik (ft)",
         "Yüzey", "Aydınlatma", "Kapalı", "LE", "HE"),
        rows,
    )


def _handle_add_runway() -> None:
    """Doğrulanmış girdileri mevcut pist ekleme fonksiyonuna iletir."""
    print("\n--- Yeni Pist Ekle ---")
    runway_id = get_int_input(
        "Pist ID (benzersiz tam sayı): ", min_value=1, max_value=2147483647,
    )
    airport_ref = get_int_input(
        "Mevcut havalimanı ID: ", min_value=1, max_value=2147483647,
    )
    airport_ident = get_non_empty_input("Havalimanı Kodu (örn. LTFM): ", uppercase=True)
    length_ft = get_int_input(
        "Pist uzunluğu (feet): ", min_value=1, max_value=2147483647,
    )
    width_ft = get_int_input(
        "Pist genişliği (feet): ", min_value=1, max_value=2147483647,
    )
    surface = get_non_empty_input("Yüzey (örn. ASPH, CONC, GRS): ", uppercase=True)
    lighted = get_int_input(
        "Aydınlatmalı mı? (0: Hayır, 1: Evet; varsayılan 0): ",
        min_value=0, max_value=1, default=0,
    )
    closed = get_int_input(
        "Kapalı mı? (0: Hayır, 1: Evet; varsayılan 0): ",
        min_value=0, max_value=1, default=0,
    )
    le_ident = get_non_empty_input("LE pist ucu (örn. 09, bilinmiyorsa -): ", uppercase=True)
    he_ident = get_non_empty_input("HE pist ucu (örn. 27, bilinmiyorsa -): ", uppercase=True)

    success = add_runway(
        runway_id=runway_id,
        airport_ref=airport_ref,
        airport_ident=airport_ident,
        length_ft=length_ft,
        width_ft=width_ft,
        surface=surface,
        lighted=lighted,
        closed=closed,
        le_ident=None if le_ident == "-" else le_ident,
        he_ident=None if he_ident == "-" else he_ident,
    )
    if not success:
        print("\nℹ️  Pist eklenemedi. Bağlantıyı, benzersiz ID'yi ve havalimanı bilgilerini kontrol edin.")


def runways_menu() -> None:
    """Pist alt menüsünü çalıştırır; 0 seçeneği çağıran ana menüye döner."""
    while True:
        print_header("PİST İŞLEMLERİ (RUNWAYS)")
        print("1. Aydınlatmalı Uzun Pistleri Listele (JOIN)")
        print("2. Yoğun Pist Yüzeylerini Listele (GROUP BY & HAVING)")
        print("3. Pistleri Listele / Havalimanına Göre Ara (SELECT)")
        print("4. Yeni Pist Ekle (INSERT)")
        print("0. Ana Menüye Dön")
        print("-" * 55)

        choice = get_int_input("Seçiminiz (0-4): ", min_value=0, max_value=4)
        if choice == 0:
            return
        elif choice == 1:
            _handle_lighted_runways()
        elif choice == 2:
            _handle_surfaces()
        elif choice == 3:
            _handle_get_runways()
        elif choice == 4:
            _handle_add_runway()
        pause()


if __name__ == "__main__":
    try:
        runways_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nPist menüsünden çıkılıyor.")
