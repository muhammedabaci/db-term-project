# Author: Muhammed Abacı

"""CLI arayüzü için ortak girdi doğrulama ve ekran formatlama araçları."""


def print_header(title: str) -> None:
    """Menüler için standart, okunabilir bir başlık çerçevesi basar."""
    line = "=" * 55
    print(f"\n{line}")
    print(f"  {title}")
    print(f"{line}")


def get_non_empty_input(prompt: str, uppercase: bool = False) -> str:
    """Kullanıcı boşluk veya boş metin girene kadar uyarır; geçerli metni döndürür."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("⚠️  Bu alan boş bırakılamaz. Lütfen tekrar deneyin.")
            continue
        return value.upper() if uppercase else value


def get_int_input(
    prompt: str,
    min_value: int | None = None,
    max_value: int | None = None,
    default: int | None = None,
) -> int:
    """Kullanıcıdan güvenli şekilde tam sayı alır; hatalı girdide programı çökertmez."""
    while True:
        raw = input(prompt).strip()

        if raw == "" and default is not None:
            return default

        try:
            value = int(raw)
        except ValueError:
            print("⚠️  Geçersiz giriş! Lütfen sadece tam sayı girin.")
            continue

        if min_value is not None and value < min_value:
            print(f"⚠️  Değer en az {min_value} olmalıdır.")
            continue

        if max_value is not None and value > max_value:
            print(f"⚠️  Değer en fazla {max_value} olmalıdır.")
            continue

        return value


def pause() -> None:
    """Sonuçların hemen kaybolmaması için kullanıcıdan onay bekler."""
    input("\nDevam etmek için Enter'a basın...")