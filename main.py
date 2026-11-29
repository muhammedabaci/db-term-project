"""Havacılık Veritabanı Yönetim Sistemi - Ana CLI Giriş Noktası."""

from cli.airports_menu import airports_menu
from cli.utils import get_int_input, pause, print_header


def _coming_soon(module_name: str) -> None:
    """Henüz bağlanmamış ekip modülleri için geçici bilgilendirme."""
    print(f"\n🚧 {module_name} menüsü henüz geliştirme aşamasında.")
    pause()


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
            _coming_soon("Pist İşlemleri (Runways)")
        elif choice == 3:
            _coming_soon("Navigasyon Cihazları (Navaids)")
        elif choice == 4:
            _coming_soon("Bölge İşlemleri (Regions)")
        elif choice == 5:
            _coming_soon("Frekans İşlemleri (Frequencies)")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Program kullanıcı tarafından sonlandırıldı (Ctrl+C).")