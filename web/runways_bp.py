# Author: Said Sezer

from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.analytics_runways import (
    get_lighted_runways,
    get_surfaces_with_many_runways,
)
from backend.runways_manager import (
    add_runway,
    delete_runway,
    get_runway_by_id,
    get_runways,
    get_runways_by_airport,
    update_runway,
)

runways_bp = Blueprint("runways", __name__, url_prefix="/runways")

DEFAULT_LIST_LIMIT = 20
DEFAULT_MIN_LENGTH_FT = 10000
DEFAULT_MIN_SURFACE_COUNT = 1000
MAX_INT32 = 2147483647


def _parse_int(raw_value: str, field_label: str, *, min_value: int = None, max_value: int = MAX_INT32):
    """Form/query değerini tam sayıya çevirir ve aralık kontrolü yapar."""
    try:
        value = int(raw_value)
    except ValueError:
        return None, f"{field_label} alanı tam sayı olmalıdır."

    if min_value is not None and value < min_value:
        return None, f"{field_label} en az {min_value} olmalıdır."
    if max_value is not None and value > max_value:
        return None, f"{field_label} en fazla {max_value} olmalıdır."
    return value, None


@runways_bp.route("/")
def index():
    """Pist arama ve listeleme sayfası."""
    raw_runway_id = request.args.get("runway_id", "").strip()
    raw_airport_ref = request.args.get("airport_ref", "").strip()
    raw_limit = request.args.get("limit", "").strip()

    runway = None
    runways = []
    limit = DEFAULT_LIST_LIMIT

    if raw_limit:
        parsed_limit, err = _parse_int(raw_limit, "Listeleme limiti", min_value=1, max_value=500)
        if err:
            flash(f"{err} Varsayılan {DEFAULT_LIST_LIMIT} kullanıldı.", "warning")
        else:
            limit = parsed_limit

    if raw_runway_id:
        runway_id, err = _parse_int(raw_runway_id, "Pist ID", min_value=1)
        if err:
            flash(err, "danger")
        else:
            runway = get_runway_by_id(runway_id)
            if runway is None:
                flash(f"#{runway_id} ID'li pist bulunamadı.", "warning")
    elif raw_airport_ref:
        airport_ref, err = _parse_int(raw_airport_ref, "Havalimanı ID (airport_ref)", min_value=1)
        if err:
            flash(err, "danger")
        else:
            runways = get_runways_by_airport(airport_ref)
            if not runways:
                flash(f"{airport_ref} ID'li havalimanına ait pist bulunamadı.", "warning")
    else:
        runways = get_runways(limit=limit)

    return render_template(
        "runways/index.html",
        runway=runway,
        runways=runways,
        search_runway_id=raw_runway_id,
        search_airport_ref=raw_airport_ref,
        limit=limit,
    )


@runways_bp.route("/add", methods=["GET", "POST"])
def add():
    """Yeni pist ekleme sayfası."""
    if request.method == "POST":
        raw_id = request.form.get("runway_id", "").strip()
        raw_airport_ref = request.form.get("airport_ref", "").strip()
        airport_ident = request.form.get("airport_ident", "").strip().upper()
        raw_length_ft = request.form.get("length_ft", "").strip()
        raw_width_ft = request.form.get("width_ft", "").strip()
        surface = request.form.get("surface", "").strip().upper()
        raw_lighted = request.form.get("lighted", "0").strip()
        raw_closed = request.form.get("closed", "0").strip()
        le_ident = request.form.get("le_ident", "").strip().upper() or None
        he_ident = request.form.get("he_ident", "").strip().upper() or None

        if not all([raw_id, raw_airport_ref, airport_ident, raw_length_ft, raw_width_ft, surface]):
            flash("Lütfen tüm zorunlu alanları doldurun.", "warning")
            return render_template("runways/add.html", form_data=request.form)

        runway_id, err = _parse_int(raw_id, "Pist ID", min_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/add.html", form_data=request.form)

        airport_ref, err = _parse_int(raw_airport_ref, "Havalimanı ID (airport_ref)", min_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/add.html", form_data=request.form)

        length_ft, err = _parse_int(raw_length_ft, "Pist uzunluğu (ft)", min_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/add.html", form_data=request.form)

        width_ft, err = _parse_int(raw_width_ft, "Pist genişliği (ft)", min_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/add.html", form_data=request.form)

        lighted, err = _parse_int(raw_lighted, "Aydınlatma durumu", min_value=0, max_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/add.html", form_data=request.form)

        closed, err = _parse_int(raw_closed, "Kapalı durumu", min_value=0, max_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/add.html", form_data=request.form)

        success = add_runway(
            runway_id=runway_id,
            airport_ref=airport_ref,
            airport_ident=airport_ident,
            length_ft=length_ft,
            width_ft=width_ft,
            surface=surface,
            lighted=lighted,
            closed=closed,
            le_ident=le_ident,
            he_ident=he_ident,
        )
        if success:
            flash(f"#{runway_id} ID'li pist ({airport_ident}) başarıyla eklendi.", "success")
            return redirect(url_for("runways.index", runway_id=runway_id))

        flash(
            "Pist eklenemedi: Aynı Pist ID zaten mevcut olabilir veya belirtilen havalimanı ID "
            "(airport_ref) airports tablosunda bulunmuyor (FK engeli).",
            "danger",
        )
        return render_template("runways/add.html", form_data=request.form)

    return render_template("runways/add.html", form_data={})


@runways_bp.route("/<int:runway_id>/edit", methods=["GET", "POST"])
def edit(runway_id):
    """Mevcut pisti güncelleme sayfası."""
    runway = get_runway_by_id(runway_id)
    if runway is None:
        flash(f"#{runway_id} ID'li pist bulunamadı.", "warning")
        return redirect(url_for("runways.index"))

    if request.method == "POST":
        raw_airport_ref = request.form.get("airport_ref", "").strip()
        airport_ident = request.form.get("airport_ident", "").strip().upper()
        raw_length_ft = request.form.get("length_ft", "").strip()
        raw_width_ft = request.form.get("width_ft", "").strip()
        surface = request.form.get("surface", "").strip().upper() or None
        raw_lighted = request.form.get("lighted", "0").strip()
        raw_closed = request.form.get("closed", "0").strip()
        le_ident = request.form.get("le_ident", "").strip().upper() or None
        he_ident = request.form.get("he_ident", "").strip().upper() or None

        if not all([raw_airport_ref, airport_ident]):
            flash("Havalimanı ID ve Havalimanı Kodu alanları zorunludur.", "warning")
            return render_template("runways/edit.html", runway=runway, form_data=request.form)

        airport_ref, err = _parse_int(raw_airport_ref, "Havalimanı ID (airport_ref)", min_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/edit.html", runway=runway, form_data=request.form)

        length_ft = None
        if raw_length_ft:
            length_ft, err = _parse_int(raw_length_ft, "Pist uzunluğu (ft)", min_value=1)
            if err:
                flash(err, "danger")
                return render_template("runways/edit.html", runway=runway, form_data=request.form)

        width_ft = None
        if raw_width_ft:
            width_ft, err = _parse_int(raw_width_ft, "Pist genişliği (ft)", min_value=1)
            if err:
                flash(err, "danger")
                return render_template("runways/edit.html", runway=runway, form_data=request.form)

        lighted, err = _parse_int(raw_lighted, "Aydınlatma durumu", min_value=0, max_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/edit.html", runway=runway, form_data=request.form)

        closed, err = _parse_int(raw_closed, "Kapalı durumu", min_value=0, max_value=1)
        if err:
            flash(err, "danger")
            return render_template("runways/edit.html", runway=runway, form_data=request.form)

        success = update_runway(
            runway_id=runway_id,
            airport_ref=airport_ref,
            airport_ident=airport_ident,
            length_ft=length_ft,
            width_ft=width_ft,
            surface=surface,
            lighted=lighted,
            closed=closed,
            le_ident=le_ident,
            he_ident=he_ident,
        )
        if success:
            flash(f"#{runway_id} ID'li pist güncellendi.", "success")
            return redirect(url_for("runways.index", runway_id=runway_id))

        flash(
            f"Güncelleme başarısız: '{airport_ref}' havalimanı ID (airport_ref) geçersiz olabilir "
            "(FK engeli) veya pist kaydı bulunamadı.",
            "danger",
        )
        return render_template("runways/edit.html", runway=runway, form_data=request.form)

    return render_template("runways/edit.html", runway=runway, form_data=None)


@runways_bp.route("/<int:runway_id>/delete", methods=["POST"])
def delete(runway_id):
    """Pist silme işlemi (sadece POST)."""
    success = delete_runway(runway_id)
    if success:
        flash(f"#{runway_id} ID'li pist silindi.", "success")
    else:
        flash(
            f"#{runway_id} ID'li pist silinemedi: Kayıt bulunamadı veya Referans Bütünlüğü (FK) "
            "engeli oluştu.",
            "danger",
        )
    return redirect(url_for("runways.index"))


@runways_bp.route("/analytics")
def analytics():
    """Pist analitik raporları (JOIN + GROUP BY/HAVING)."""
    raw_min_length = request.args.get("min_length", str(DEFAULT_MIN_LENGTH_FT)).strip()
    raw_min_count = request.args.get("min_count", str(DEFAULT_MIN_SURFACE_COUNT)).strip()

    min_length = DEFAULT_MIN_LENGTH_FT
    if raw_min_length:
        parsed_length, err = _parse_int(raw_min_length, "Minimum pist uzunluğu", min_value=0)
        if err:
            flash(f"{err} Varsayılan {DEFAULT_MIN_LENGTH_FT} ft kullanıldı.", "warning")
        else:
            min_length = parsed_length

    min_count = DEFAULT_MIN_SURFACE_COUNT
    if raw_min_count:
        parsed_count, err = _parse_int(raw_min_count, "Minimum pist sayısı", min_value=0)
        if err:
            flash(f"{err} Varsayılan {DEFAULT_MIN_SURFACE_COUNT} kullanıldı.", "warning")
        else:
            min_count = parsed_count

    lighted_runways = get_lighted_runways(min_length)
    surface_stats = get_surfaces_with_many_runways(min_count)

    return render_template(
        "runways/analytics.html",
        min_length=min_length,
        min_count=min_count,
        lighted_runways=lighted_runways,
        surface_stats=surface_stats,
    )
