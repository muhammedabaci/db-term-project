# Author: Muhammed Sait Alçın
"""Flask pages for searching and managing navigation aids (navaids)."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.analytics_navaids import (
    get_navaid_type_counts_over,
    get_navaids_by_country,
)
from backend.navaids_manager import (
    delete_navaid,
    get_navaid_by_id,
    insert_basic_navaid,
    update_navaid,
)

navaids_bp = Blueprint("navaids", __name__, url_prefix="/navaids")


def _optional_integer(raw_value, label, minimum=0):
    """Parse an optional integer form value and report a friendly error."""
    value = raw_value.strip()
    if not value:
        return None

    try:
        parsed = int(value)
    except ValueError:
        flash(f"{label} tam sayı olmalıdır.", "danger")
        return None

    if parsed < minimum:
        flash(f"{label} en az {minimum} olmalıdır.", "danger")
        return None
    return parsed


@navaids_bp.route("/")
def index():
    """Search for one navaid by its database ID."""
    raw_id = request.args.get("navaid_id", "").strip()
    navaid = None
    if raw_id:
        navaid_id = _optional_integer(raw_id, "Navaid ID", minimum=1)
        if navaid_id is not None:
            navaid = get_navaid_by_id(navaid_id)
            if navaid is None:
                flash(f"{navaid_id} ID'li navigasyon cihazı bulunamadı.", "warning")

    return render_template(
        "navaids/index.html",
        navaid=navaid,
        search_id=raw_id,
    )


@navaids_bp.route("/add", methods=["GET", "POST"])
def add():
    """Insert a navaid through the existing backend manager."""
    if request.method == "POST":
        raw_id = request.form.get("navaid_id", "").strip()
        ident = request.form.get("ident", "").strip().upper()
        name = request.form.get("name", "").strip()
        navaid_type = request.form.get("navaid_type", "").strip().upper()
        raw_frequency = request.form.get("frequency_khz", "").strip()
        iso_country = request.form.get("iso_country", "").strip().upper() or None
        power = request.form.get("power", "").strip() or None
        associated_airport = request.form.get("associated_airport", "").strip().upper() or None

        if not all([raw_id, ident, name, navaid_type]):
            flash("Navaid ID, ident, ad ve tür alanlarını doldurun.", "warning")
            return render_template("navaids/add.html")

        navaid_id = _optional_integer(raw_id, "Navaid ID", minimum=1)
        if navaid_id is None:
            return render_template("navaids/add.html")

        frequency = _optional_integer(raw_frequency, "Frekans", minimum=0)
        if raw_frequency and frequency is None:
            return render_template("navaids/add.html")

        success = insert_basic_navaid(
            navaid_id,
            ident,
            name,
            navaid_type,
            frequency_khz=frequency or None,
            iso_country=iso_country,
            power=power,
            associated_airport=associated_airport,
        )
        if success:
            flash(f"'{name}' navigasyon cihazı eklendi.", "success")
            return redirect(url_for("navaids.index", navaid_id=navaid_id))

        flash(
            "Ekleme başarısız: ID zaten kullanılıyor veya ülke/havalimanı referansı geçersiz olabilir.",
            "danger",
        )

    return render_template("navaids/add.html")


@navaids_bp.route("/<int:navaid_id>/edit", methods=["GET", "POST"])
def edit(navaid_id):
    """Update a navaid's editable fields; its primary key stays unchanged."""
    navaid = get_navaid_by_id(navaid_id)
    if navaid is None:
        flash(f"{navaid_id} ID'li navigasyon cihazı bulunamadı.", "warning")
        return redirect(url_for("navaids.index"))

    if request.method == "POST":
        ident = request.form.get("ident", "").strip().upper()
        name = request.form.get("name", "").strip()
        navaid_type = request.form.get("navaid_type", "").strip().upper()
        raw_frequency = request.form.get("frequency_khz", "").strip()
        iso_country = request.form.get("iso_country", "").strip().upper() or None
        power = request.form.get("power", "").strip() or None
        associated_airport = request.form.get("associated_airport", "").strip().upper() or None

        if not all([ident, name, navaid_type]):
            flash("Ident, ad ve tür alanlarını doldurun.", "warning")
            return render_template("navaids/edit.html", navaid=navaid)

        frequency = _optional_integer(raw_frequency, "Frekans", minimum=0)
        if raw_frequency and frequency is None:
            return render_template("navaids/edit.html", navaid=navaid)

        success = update_navaid(
            navaid_id,
            ident,
            name,
            navaid_type,
            new_frequency_khz=frequency or None,
            new_iso_country=iso_country,
            new_power=power,
            new_associated_airport=associated_airport,
        )
        if success:
            flash(f"{navaid_id} ID'li navigasyon cihazı güncellendi.", "success")
            return redirect(url_for("navaids.index", navaid_id=navaid_id))

        flash(
            "Güncelleme başarısız: kayıt bulunamadı veya ülke/havalimanı referansı geçersiz olabilir.",
            "danger",
        )

    return render_template("navaids/edit.html", navaid=navaid)


@navaids_bp.route("/<int:navaid_id>/delete", methods=["POST"])
def delete(navaid_id):
    """Delete a navaid only in response to an explicit POST request."""
    if delete_navaid(navaid_id):
        flash(f"{navaid_id} ID'li navigasyon cihazı silindi.", "success")
    else:
        flash(
            f"{navaid_id} ID'li kayıt silinemedi: kayıt bulunamadı veya veritabanı işlemi başarısız oldu.",
            "danger",
        )
    return redirect(url_for("navaids.index"))


@navaids_bp.route("/analytics")
def analytics():
    """Display country JOIN results and type GROUP BY/HAVING counts."""
    country_code = request.args.get("country_code", "").strip().upper()
    raw_minimum = request.args.get("min_count", "100").strip()
    minimum_count = _optional_integer(raw_minimum, "Asgari cihaz sayısı", minimum=0)
    if minimum_count is None:
        minimum_count = 100

    country_rows = get_navaids_by_country(country_code) if country_code else []
    if country_code and not country_rows:
        flash(f"'{country_code}' için cihaz bulunamadı veya rapor alınamadı.", "warning")

    type_rows = get_navaid_type_counts_over(minimum_count)
    return render_template(
        "navaids/analytics.html",
        country_code=country_code,
        country_rows=country_rows,
        minimum_count=minimum_count,
        type_rows=type_rows,
    )
