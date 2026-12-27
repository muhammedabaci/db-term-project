# Author: Umut Şener
from flask import Blueprint, flash, redirect, render_template, request, url_for

from backend.airport_comments_manager import (
    delete_comment,
    get_comments_by_airport,
    insert_comment,
    update_comment,
)

comments_bp = Blueprint("comments", __name__, url_prefix="/comments")

MAX_INT = 2147483647
LOOKUP_LIMIT = 100000


def _parse_positive_int(raw):
    """Returns a positive int (fits INTEGER) or None."""
    try:
        value = int(str(raw).strip())
    except (TypeError, ValueError):
        return None
    return value if 0 < value <= MAX_INT else None


def _find_comment(airport_ref, comment_id):
    """Finds one comment (by id) among an airport's comments, or None."""
    for row in get_comments_by_airport(airport_ref, LOOKUP_LIMIT):
        if row[0] == comment_id:
            return row
    return None


@comments_bp.route("/")
def index():
    """Havalimanına göre yorum arama ve listeleme sayfası."""
    raw_ref = request.args.get("airport_ref", "").strip()
    raw_limit = request.args.get("limit", "").strip()
    airport_ref = None
    rows = None

    limit = 20
    if raw_limit:
        parsed = _parse_positive_int(raw_limit)
        if parsed is None:
            flash("Kayıt sayısı pozitif bir tam sayı olmalıdır; varsayılan 20 kullanıldı.", "warning")
        else:
            limit = min(parsed, 200)

    if raw_ref:
        airport_ref = _parse_positive_int(raw_ref)
        if airport_ref is None:
            flash("Havalimanı ID pozitif bir tam sayı olmalıdır.", "danger")
        else:
            rows = get_comments_by_airport(airport_ref, limit)
            if not rows:
                flash(
                    f"{airport_ref} ID'li havalimanına ait yorum bulunamadı.",
                    "warning",
                )

    return render_template(
        "comments/index.html",
        rows=rows,
        search_ref=raw_ref,
        airport_ref=airport_ref,
        limit=limit,
    )


@comments_bp.route("/add", methods=["GET", "POST"])
def add():
    """Yeni yorum ekleme sayfası."""
    form = {}
    if request.method == "POST":
        form = request.form
        comment_id = _parse_positive_int(form.get("comment_id"))
        airport_ref = _parse_positive_int(form.get("airport_ref"))
        raw_thread = form.get("thread_ref", "").strip()
        thread_ref = _parse_positive_int(raw_thread) if raw_thread else None
        ident = form.get("airport_ident", "").strip().upper()
        nickname = form.get("member_nickname", "").strip() or None
        subject = form.get("subject", "").strip()
        body = form.get("body", "").strip()

        if (
            None in (comment_id, airport_ref)
            or (raw_thread and thread_ref is None)
            or not ident
            or not subject
            or not body
        ):
            flash(
                "Lütfen tüm zorunlu alanları doğru doldurun "
                "(ID'ler pozitif tam sayı olmalı, konu ve yorum boş bırakılamaz).",
                "warning",
            )
            return render_template("comments/add.html", form=form)

        if insert_comment(comment_id, thread_ref, airport_ref, ident, nickname, subject, body):
            flash(f"Yorum eklendi (ID: {comment_id}).", "success")
            return redirect(url_for("comments.index", airport_ref=airport_ref))

        flash(
            "Ekleme başarısız: Aynı ID zaten mevcut olabilir veya havalimanı ID'si geçersiz.",
            "danger",
        )

    return render_template("comments/add.html", form=form)


@comments_bp.route("/airport/<int:airport_ref>/<int:comment_id>/edit", methods=["GET", "POST"])
def edit(airport_ref, comment_id):
    """Mevcut yorumu güncelleme sayfası."""
    row = _find_comment(airport_ref, comment_id)
    if row is None:
        flash(f"{comment_id} ID'li yorum bulunamadı.", "warning")
        return redirect(url_for("comments.index", airport_ref=airport_ref))

    if request.method == "POST":
        nickname = request.form.get("member_nickname", "").strip() or None
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()

        if not subject or not body:
            flash("Konu ve yorum metni boş bırakılamaz.", "warning")
            return render_template("comments/edit.html", row=row)

        # row: (id, thread_ref, airport_ref, airport_ident, comment_date, nickname, subject, body)
        if update_comment(comment_id, row[1], airport_ref, row[3], nickname, subject, body):
            flash(f"Yorum güncellendi (ID: {comment_id}).", "success")
            return redirect(url_for("comments.index", airport_ref=airport_ref))

        flash("Güncelleme başarısız: Kayıt bulunamadı veya değerler geçersiz.", "danger")

    return render_template("comments/edit.html", row=row)


@comments_bp.route("/<int:comment_id>/delete", methods=["POST"])
def delete(comment_id):
    """Yorum silme işlemi (sadece POST)."""
    airport_ref = _parse_positive_int(request.form.get("airport_ref"))

    if delete_comment(comment_id):
        flash(f"Yorum silindi (ID: {comment_id}).", "success")
    else:
        flash(f"{comment_id} ID'li yorum silinemedi: Kayıt bulunamadı.", "danger")

    if airport_ref:
        return redirect(url_for("comments.index", airport_ref=airport_ref))
    return redirect(url_for("comments.index"))
