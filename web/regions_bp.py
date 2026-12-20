# Author: Osman Nuri Akdeniz

from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.analytics_regions import (
    get_regions_by_continent,
    get_regions_with_many_airports,
)
from backend.regions_manager import (
    delete_region,
    get_regions_by_country,
    insert_region,
    update_region,
)

regions_bp = Blueprint("regions", __name__, url_prefix="/regions")

CONTINENTS = ["AF", "AN", "AS", "EU", "NA", "OC", "SA"]


def _find_region(code, country):
    """
    Bölge kodundan tek bir bölgeyi bulur.
    Backend'de koda göre arama fonksiyonu olmadığı için (backend'e dokunmuyoruz),
    bölgenin ülkesindeki bölgeler listesi içinde arıyoruz.
    Ülke verilmezse bölge kodunun ilk kısmı (TR-34 -> TR) denenir.
    Satır: (id, code, local_code, name, continent, iso_country) veya None
    """
    candidates = [country] if country else []
    prefix = code.split("-", 1)[0]
    if prefix not in candidates:
        candidates.append(prefix)

    for candidate in candidates:
        for row in get_regions_by_country(candidate) or []:
            if row[1] == code:
                return row
    return None


@regions_bp.route("/")
def index():
    """Ülke koduna göre bölge listeleme sayfası."""
    country = request.args.get("country", "").strip().upper()
    regions = get_regions_by_country(country) if country else None

    if country and not regions:
        flash(f"'{country}' ülke koduna ait bölge bulunamadı.", "warning")

    return render_template("regions/index.html", regions=regions, search_country=country)


@regions_bp.route("/add", methods=["GET", "POST"])
def add():
    """Yeni bölge ekleme sayfası."""
    if request.method == "POST":
        raw_id = request.form.get("region_id", "").strip()
        code = request.form.get("code", "").strip().upper()
        local_code = request.form.get("local_code", "").strip().upper()
        name = request.form.get("name", "").strip()
        continent = request.form.get("continent", "").strip().upper()
        iso_country = request.form.get("iso_country", "").strip().upper()
        # İsteğe bağlı alanlar: boş bırakılırsa veritabanına NULL olarak gider
        wikipedia_link = request.form.get("wikipedia_link", "").strip() or None
        keywords = request.form.get("keywords", "").strip() or None

        if not all([raw_id, code, local_code, name, continent, iso_country]):
            flash("Lütfen zorunlu alanların tümünü doldurun.", "warning")
            return render_template("regions/add.html", continents=CONTINENTS)

        try:
            region_id = int(raw_id)
        except ValueError:
            flash("Bölge ID alanı tam sayı olmalıdır.", "danger")
            return render_template("regions/add.html", continents=CONTINENTS)

        success = insert_region(
            region_id, code, local_code, name, continent, iso_country, wikipedia_link, keywords
        )
        if success:
            flash(f"'{name}' ({code}) başarıyla eklendi.", "success")
            return redirect(url_for("regions.index", country=iso_country))

        flash(
            "Ekleme başarısız: Aynı ID/kod zaten mevcut olabilir veya ülke kodu countries "
            "tablosunda bulunmuyor.",
            "danger",
        )

    return render_template("regions/add.html", continents=CONTINENTS)


@regions_bp.route("/<code>/edit", methods=["GET", "POST"])
def edit(code):
    """Mevcut bölgeyi güncelleme sayfası (ad, kıta, ülke)."""
    country = request.args.get("country", "").strip().upper()
    region = _find_region(code, country)
    if region is None:
        flash(f"'{code}' koduna sahip bölge bulunamadı.", "warning")
        return redirect(url_for("regions.index", country=country))

    if request.method == "POST":
        new_name = request.form.get("name", "").strip()
        new_continent = request.form.get("continent", "").strip().upper()
        new_iso_country = request.form.get("iso_country", "").strip().upper()

        if not all([new_name, new_continent, new_iso_country]):
            flash("Lütfen tüm alanları doldurun.", "warning")
            return render_template("regions/edit.html", region=region, continents=CONTINENTS)

        success = update_region(code, new_name, new_continent, new_iso_country)
        if success:
            flash(f"'{code}' kodlu bölge güncellendi.", "success")
            return redirect(url_for("regions.index", country=new_iso_country))

        flash(
            f"Güncelleme başarısız: '{new_iso_country}' ülke kodu countries tablosunda "
            "bulunmuyor olabilir.",
            "danger",
        )

    return render_template("regions/edit.html", region=region, continents=CONTINENTS)


@regions_bp.route("/<code>/delete", methods=["POST"])
def delete(code):
    """Bölge silme işlemi (sadece POST)."""
    country = request.form.get("country", "").strip().upper()
    success = delete_region(code)
    if success:
        flash(f"'{code}' kodlu bölge silindi.", "success")
    else:
        flash(
            f"'{code}' silinemedi: Kayıt bulunamadı veya bu bölgeye bağlı havalimanı kayıtları "
            "nedeniyle Referans Bütünlüğü (FK) engeli oluştu.",
            "danger",
        )
    return redirect(url_for("regions.index", country=country))


@regions_bp.route("/analytics")
def analytics():
    """Bölge analitik raporları (JOIN + GROUP BY/HAVING)."""
    continent = request.args.get("continent", "").strip().upper()
    raw_min = request.args.get("min_count", "100").strip()

    try:
        min_count = int(raw_min) if raw_min else 100
    except ValueError:
        min_count = 100
        flash("Minimum havalimanı sayısı tam sayı olmalıdır; varsayılan 100 kullanıldı.", "warning")

    continent_regions = get_regions_by_continent(continent) if continent else []
    if continent and not continent_regions:
        flash(f"'{continent}' kıtasında bölge bulunamadı.", "warning")

    region_stats = get_regions_with_many_airports(min_count)

    return render_template(
        "regions/analytics.html",
        continents=CONTINENTS,
        search_continent=continent,
        continent_regions=continent_regions,
        min_count=min_count,
        region_stats=region_stats,
    )
