# Author: Osman Nuri Akdeniz

from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.countries_manager import (
    delete_country,
    get_country_by_code,
    insert_country,
    update_country,
)

countries_bp = Blueprint("countries", __name__, url_prefix="/countries")

CONTINENTS = ["AF", "AN", "AS", "EU", "NA", "OC", "SA"]


@countries_bp.route("/")
def index():
    """Ülke arama ve görüntüleme sayfası."""
    code = request.args.get("code", "").strip().upper()
    country = get_country_by_code(code) if code else None

    if code and country is None:
        flash(f"'{code}' koduna sahip ülke bulunamadı.", "warning")

    return render_template("countries/index.html", country=country, search_code=code)


@countries_bp.route("/add", methods=["GET", "POST"])
def add():
    """Yeni ülke ekleme sayfası."""
    if request.method == "POST":
        raw_id = request.form.get("country_id", "").strip()
        code = request.form.get("code", "").strip().upper()
        name = request.form.get("name", "").strip()
        continent = request.form.get("continent", "").strip().upper()
        # İsteğe bağlı alanlar: boş bırakılırsa veritabanına NULL olarak gider
        wikipedia_link = request.form.get("wikipedia_link", "").strip() or None
        keywords = request.form.get("keywords", "").strip() or None

        if not all([raw_id, code, name, continent]):
            flash("Lütfen zorunlu alanların tümünü doldurun.", "warning")
            return render_template("countries/add.html", continents=CONTINENTS)

        try:
            country_id = int(raw_id)
        except ValueError:
            flash("Ülke ID alanı tam sayı olmalıdır.", "danger")
            return render_template("countries/add.html", continents=CONTINENTS)

        success = insert_country(country_id, code, name, continent, wikipedia_link, keywords)
        if success:
            flash(f"'{name}' ({code}) başarıyla eklendi.", "success")
            return redirect(url_for("countries.index", code=code))

        flash(
            "Ekleme başarısız: Aynı ID/kod zaten mevcut olabilir veya kıta kodu geçersiz.",
            "danger",
        )

    return render_template("countries/add.html", continents=CONTINENTS)


@countries_bp.route("/<code>/edit", methods=["GET", "POST"])
def edit(code):
    """Mevcut ülkeyi güncelleme sayfası (ad ve kıta)."""
    country = get_country_by_code(code)
    if country is None:
        flash(f"'{code}' koduna sahip ülke bulunamadı.", "warning")
        return redirect(url_for("countries.index"))

    if request.method == "POST":
        new_name = request.form.get("name", "").strip()
        new_continent = request.form.get("continent", "").strip().upper()

        if not all([new_name, new_continent]):
            flash("Lütfen tüm alanları doldurun.", "warning")
            return render_template("countries/edit.html", country=country, continents=CONTINENTS)

        success = update_country(code, new_name, new_continent)
        if success:
            flash(f"'{code}' kodlu ülke güncellendi.", "success")
            return redirect(url_for("countries.index", code=code))

        flash(f"Güncelleme başarısız: '{new_continent}' kıta kodu geçersiz olabilir.", "danger")

    return render_template("countries/edit.html", country=country, continents=CONTINENTS)


@countries_bp.route("/<code>/delete", methods=["POST"])
def delete(code):
    """Ülke silme işlemi (sadece POST)."""
    success = delete_country(code)
    if success:
        flash(f"'{code}' kodlu ülke silindi.", "success")
    else:
        flash(
            f"'{code}' silinemedi: Kayıt bulunamadı veya bu ülkeye bağlı bölge/havalimanı/navaid "
            "kayıtları nedeniyle Referans Bütünlüğü (FK) engeli oluştu.",
            "danger",
        )
    return redirect(url_for("countries.index"))
