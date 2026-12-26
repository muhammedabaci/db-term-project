# Author: Umut Şener
import math

from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.airport_frequencies_manager import (
    delete_frequency,
    get_frequencies_by_airport,
    insert_frequency,
    update_frequency,
)
from backend.analytics_frequencies import (
    get_airports_by_frequency_type,
    get_frequency_types_over_threshold,
)

frequencies_bp = Blueprint("frequencies", __name__, url_prefix="/frequencies")

MAX_INT = 2147483647


def _parse_positive_int(raw):
    """Returns a positive int (fits INTEGER) or None."""
    try:
        value = int(str(raw).strip())
    except (TypeError, ValueError):
        return None
    return value if 0 < value <= MAX_INT else None


def _parse_mhz(raw):
    """Returns a valid frequency (0 < MHz <= 9999.999) or None. Accepts comma or dot."""
    try:
        value = float(str(raw).strip().replace(",", "."))
    except (TypeError, ValueError):
        return None
    if not math.isfinite(value) or value <= 0 or value > 9999.999:
        return None
    return round(value, 3)


def _find_frequency(airport_ref, freq_id):
    """Finds one row (by id) among an airport's frequencies, or None."""
    for row in get_frequencies_by_airport(airport_ref):
        if row[0] == freq_id:
            return row
    return None


@frequencies_bp.route("/")
def index():
    """Havalimanına göre frekans arama ve listeleme sayfası."""
    raw_ref = request.args.get("airport_ref", "").strip()
    airport_ref = None
    rows = None

    if raw_ref:
        airport_ref = _parse_positive_int(raw_ref)
        if airport_ref is None:
            flash("Havalimanı ID pozitif bir tam sayı olmalıdır.", "danger")
        else:
            rows = get_frequencies_by_airport(airport_ref)
            if not rows:
                flash(
                    f"{airport_ref} ID'li havalimanına ait frekans kaydı bulunamadı.",
                    "warning",
                )

    return render_template(
        "frequencies/index.html",
        rows=rows,
        search_ref=raw_ref,
        airport_ref=airport_ref,
    )


@frequencies_bp.route("/add", methods=["GET", "POST"])
def add():
    """Yeni frekans ekleme sayfası."""
    form = {}
    if request.method == "POST":
        form = request.form
        freq_id = _parse_positive_int(form.get("freq_id"))
        airport_ref = _parse_positive_int(form.get("airport_ref"))
        ident = form.get("airport_ident", "").strip().upper()
        freq_type = form.get("freq_type", "").strip().upper()
        description = form.get("description", "").strip() or None
        mhz = _parse_mhz(form.get("frequency_mhz"))

        if None in (freq_id, airport_ref, mhz) or not ident or not freq_type:
            flash(
                "Lütfen tüm zorunlu alanları doğru doldurun "
                "(ID'ler pozitif tam sayı, frekans geçerli bir sayı olmalı).",
                "warning",
            )
            return render_template("frequencies/add.html", form=form)

        if insert_frequency(freq_id, airport_ref, ident, freq_type, description, mhz):
            flash(f"Frekans kaydı eklendi (ID: {freq_id}).", "success")
            return redirect(url_for("frequencies.index", airport_ref=airport_ref))

        flash(
            "Ekleme başarısız: Aynı ID zaten mevcut olabilir veya havalimanı ID'si geçersiz.",
            "danger",
        )

    return render_template("frequencies/add.html", form=form)


@frequencies_bp.route("/airport/<int:airport_ref>/<int:freq_id>/edit", methods=["GET", "POST"])
def edit(airport_ref, freq_id):
    """Mevcut frekansı güncelleme sayfası."""
    row = _find_frequency(airport_ref, freq_id)
    if row is None:
        flash(f"{freq_id} ID'li frekans kaydı bulunamadı.", "warning")
        return redirect(url_for("frequencies.index", airport_ref=airport_ref))

    if request.method == "POST":
        new_type = request.form.get("freq_type", "").strip().upper()
        new_description = request.form.get("description", "").strip() or None
        new_mhz = _parse_mhz(request.form.get("frequency_mhz"))

        if not new_type or new_mhz is None:
            flash("Lütfen tip ve geçerli bir frekans (MHz) girin.", "warning")
            return render_template("frequencies/edit.html", row=row)

        if update_frequency(freq_id, airport_ref, row[2], new_type, new_description, new_mhz):
            flash(f"Frekans kaydı güncellendi (ID: {freq_id}).", "success")
            return redirect(url_for("frequencies.index", airport_ref=airport_ref))

        flash("Güncelleme başarısız: Kayıt bulunamadı veya değerler geçersiz.", "danger")

    return render_template("frequencies/edit.html", row=row)


@frequencies_bp.route("/<int:freq_id>/delete", methods=["POST"])
def delete(freq_id):
    """Frekans silme işlemi (sadece POST)."""
    airport_ref = _parse_positive_int(request.form.get("airport_ref"))

    if delete_frequency(freq_id):
        flash(f"Frekans kaydı silindi (ID: {freq_id}).", "success")
    else:
        flash(f"{freq_id} ID'li frekans kaydı silinemedi: Kayıt bulunamadı.", "danger")

    if airport_ref:
        return redirect(url_for("frequencies.index", airport_ref=airport_ref))
    return redirect(url_for("frequencies.index"))


@frequencies_bp.route("/analytics")
def analytics():
    """Frekans analitik raporları (JOIN + GROUP BY/HAVING)."""
    freq_type = request.args.get("freq_type", "").strip().upper()
    raw_min = request.args.get("min_count", "").strip()

    if raw_min:
        min_count = _parse_positive_int(raw_min)
        if min_count is None:
            min_count = 500
            flash(
                "Minimum kayıt sayısı pozitif bir tam sayı olmalıdır; varsayılan 500 kullanıldı.",
                "warning",
            )
    else:
        min_count = 500

    airport_rows = None
    if freq_type:
        airport_rows = get_airports_by_frequency_type(freq_type, 50)
        if not airport_rows:
            flash(f"{freq_type} tipinde frekansı olan havalimanı bulunamadı.", "warning")

    type_stats = get_frequency_types_over_threshold(min_count)

    return render_template(
        "frequencies/analytics.html",
        freq_type=freq_type,
        airport_rows=airport_rows,
        min_count=min_count,
        type_stats=type_stats,
    )
