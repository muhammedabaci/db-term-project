# Author: Muhammed Abacı

from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.airports_manager import (
    delete_airport,
    get_airport_by_ident,
    insert_basic_airport,
    update_airport,
)
from backend.analytics_airports import (
    get_airport_location_details,
    get_countries_with_many_airports,
)

airports_bp = Blueprint("airports", __name__, url_prefix="/airports")


@airports_bp.route("/")
def index():
    """Havalimanı arama ve görüntüleme sayfası."""
    ident = request.args.get("ident", "").strip().upper()
    airport = get_airport_by_ident(ident) if ident else None

    if ident and airport is None:
        flash(f"'{ident}' koduna sahip havalimanı bulunamadı.", "warning")

    return render_template("airports/index.html", airport=airport, search_ident=ident)


@airports_bp.route("/add", methods=["GET", "POST"])
def add():
    """Yeni havalimanı ekleme sayfası."""
    if request.method == "POST":
        raw_id = request.form.get("airport_id", "").strip()
        ident = request.form.get("ident", "").strip().upper()
        name = request.form.get("name", "").strip()
        airport_type = request.form.get("airport_type", "").strip()
        iso_country = request.form.get("iso_country", "").strip().upper()

        if not all([raw_id, ident, name, airport_type, iso_country]):
            flash("Lütfen tüm alanları doldurun.", "warning")
            return render_template("airports/add.html")

        try:
            airport_id = int(raw_id)
        except ValueError:
            flash("Havalimanı ID alanı tam sayı olmalıdır.", "danger")
            return render_template("airports/add.html")

        success = insert_basic_airport(airport_id, ident, name, airport_type, iso_country)
        if success:
            flash(f"'{name}' ({ident}) başarıyla eklendi.", "success")
            return redirect(url_for("airports.index", ident=ident))

        flash(
            "Ekleme başarısız: Aynı ID/kod zaten mevcut olabilir veya ülke kodu geçersiz.",
            "danger",
        )

    return render_template("airports/add.html")


@airports_bp.route("/<ident>/edit", methods=["GET", "POST"])
def edit(ident):
    """Mevcut havalimanını güncelleme sayfası."""
    airport = get_airport_by_ident(ident)
    if airport is None:
        flash(f"'{ident}' koduna sahip havalimanı bulunamadı.", "warning")
        return redirect(url_for("airports.index"))

    if request.method == "POST":
        new_name = request.form.get("name", "").strip()
        new_type = request.form.get("airport_type", "").strip()
        new_iso_country = request.form.get("iso_country", "").strip().upper()

        if not all([new_name, new_type, new_iso_country]):
            flash("Lütfen tüm alanları doldurun.", "warning")
            return render_template("airports/edit.html", airport=airport)

        success = update_airport(ident, new_name, new_type, new_iso_country)
        if success:
            flash(f"'{ident}' kodlu havalimanı güncellendi.", "success")
            return redirect(url_for("airports.index", ident=ident))

        flash(
            f"Güncelleme başarısız: '{new_iso_country}' ülke kodu geçersiz olabilir.",
            "danger",
        )

    return render_template("airports/edit.html", airport=airport)


@airports_bp.route("/<ident>/delete", methods=["POST"])
def delete(ident):
    """Havalimanı silme işlemi (sadece POST)."""
    success = delete_airport(ident)
    if success:
        flash(f"'{ident}' kodlu havalimanı silindi.", "success")
    else:
        flash(
            f"'{ident}' silinemedi: Kayıt bulunamadı veya bağlı pist/frekans/yorum/navaid "
            "kayıtları nedeniyle Referans Bütünlüğü (FK) engeli oluştu.",
            "danger",
        )
    return redirect(url_for("airports.index"))


@airports_bp.route("/analytics")
def analytics():
    """Havalimanı analitik raporları (JOIN + GROUP BY/HAVING)."""
    ident = request.args.get("ident", "").strip().upper()
    raw_min = request.args.get("min_count", "50").strip()

    try:
        min_count = int(raw_min) if raw_min else 50
    except ValueError:
        min_count = 50
        flash("Minimum havalimanı sayısı tam sayı olmalıdır; varsayılan 50 kullanıldı.", "warning")

    location_info = get_airport_location_details(ident) if ident else None
    if ident and location_info is None:
        flash(f"'{ident}' için lokasyon detayı bulunamadı.", "warning")

    country_stats = get_countries_with_many_airports(min_count)

    return render_template(
        "airports/analytics.html",
        search_ident=ident,
        location_info=location_info,
        min_count=min_count,
        country_stats=country_stats,
    )