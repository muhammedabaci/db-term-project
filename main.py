# Author: Muhammed Abacı

"""Havacılık Veritabanı Yönetim Sistemi - Ana CLI Giriş Noktası."""

from cli.airports_menu import airports_menu
from cli.frequencies_menu import frequencies_menu
from cli.navaids_menu import navaids_menu
from cli.regions_menu import regions_menu
from cli.runways_menu import runways_menu
from cli.utils import get_int_input, print_header


def main() -> None:
    """Ana menü döngüsünü çalıştırır."""
    while True:
        print_header("✈️  HAVACILIK VERİTABANI YÖNETİM SİSTEMİ")
        print("1. Havalimanı İşlemleri (Airports)")
        print("2. Pist İşlemleri (Runways)")
        print("3. Navigasyon Cihazları (Navaids)")
        print("4. Bölge İşlemleri (Regions)")
        print("5. Frekans İşlemleri (Frequencies)")
        print("0. Çıkış")
        print("-" * 55)

        choice = get_int_input("Seçiminiz (0-5): ", min_value=0, max_value=5)

        if choice == 0:
            print("\n👋 Sistemden çıkılıyor. İyi çalışmalar!")
            break
        elif choice == 1:
            airports_menu()
        elif choice == 2:
            runways_menu()
        elif choice == 3:
            navaids_menu()
        elif choice == 4:
            regions_menu()
        elif choice == 5:
            frequencies_menu()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\n⚠️  Program kullanıcı tarafından sonlandırıldı.")