import mimetypes
import os
import re
import socket
import time
import urllib.parse
import urllib.request
from functools import wraps

import ulid
from flask import (
    Blueprint,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from sqlalchemy import func, text

from extensions import db
from models import Concert, Order, User
from route.public import current_user, sold_map
from utils import format_created, now_wib, page_links, paginate

bp = Blueprint("dashboard", __name__)

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UPLOADS = os.path.join(APP_DIR, "public", "uploads")
BACKUPS = os.path.join(APP_DIR, "backups")

SUFFIX = {
    "image/jpeg": ".jpeg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "text/plain": ".txt",
}

FILE_RE = re.compile(r"file://", re.IGNORECASE)


def _is_file_link(link):
    probe = link
    for _ in range(4):
        decoded = urllib.parse.unquote(probe)
        if decoded == probe:
            break
        probe = decoded
    return (
        bool(FILE_RE.search(probe))
        or urllib.parse.urlparse(link).scheme.lower() == "file"
    )


def _gate(*roles):
    def wrap(fn):
        @wraps(fn)
        def inner(*args, **kwargs):
            if not session.get("uid"):
                return redirect(url_for("public.login"))
            role = session.get("role")
            if role not in roles:
                if role == "fan":
                    return redirect(url_for("public.my_tickets"))
                abort(403)
            return fn(*args, **kwargs)

        return inner

    return wrap


console_required = _gate("promoter", "admin")
admin_required = _gate("admin")


def _own_concert_or_404(ulid_str):
    try:
        concert = db.session.get(Concert, str(ulid.parse(ulid_str)))
    except Exception:
        abort(404)
    if not concert:
        abort(404)
    user = current_user()
    if session.get("role") != "admin" and (
        user is None or concert.promoter_id != user.id
    ):
        abort(404)
    return concert


def _store_poster(concert, upload, link):
    if upload and upload.filename:
        data, mime = upload.read(), upload.mimetype
    elif link:
        if _is_file_link(link):
            raise ValueError("file links are not allowed")
        parsed = urllib.parse.urlparse(link)
        if parsed.scheme.lower() in ("http", "https"):
            with urllib.request.urlopen(link) as response:
                data, mime = response.read(), response.headers.get_content_type()
        else:
            host, port = parsed.hostname or "", parsed.port or 70
            payload = urllib.parse.unquote(parsed.path).lstrip("/")
            if parsed.scheme.lower() == "gopher" and payload.startswith("_"):
                payload = payload[1:]
            with socket.create_connection((host, port), timeout=5) as sock:
                sock.sendall((payload + "\r\n").encode())
                data = sock.recv(65536)
            mime = "text/plain"
    else:
        return False
    name = f"{concert.id}-{int(time.time())}{SUFFIX.get(mime, '.bin')}"
    with open(os.path.join(UPLOADS, name), "wb") as handle:
        handle.write(data)
    concert.poster = f"uploads/{name}"
    return True


def _my_concert_ids():
    user = current_user()
    if session.get("role") == "admin":
        return [row[0] for row in db.session.query(Concert.id).all()]
    return (
        [
            row[0]
            for row in db.session.query(Concert.id).filter_by(promoter_id=user.id).all()
        ]
        if user
        else []
    )


@bp.route("/dashboard")
@console_required
def home():
    user = current_user()
    today = now_wib().strftime("%Y-%m-%d")
    if session.get("role") == "admin":
        tickets_sold = int(
            db.session.query(func.sum(Order.tickets))
            .filter(Order.status.in_(("paid", "settlement")))
            .scalar()
            or 0
        )
        stats = {
            "users_total": db.session.query(User).count(),
            "concerts_total": db.session.query(Concert).count(),
            "orders_total": db.session.query(Order).count(),
            "tickets_sold": tickets_sold,
        }
        return render_template("dashboard/home_admin.html", stats=stats)
    concerts = Concert.query.filter_by(promoter_id=user.id).all() if user else []
    ids = [c.id for c in concerts]
    sold = sold_map(ids) if ids else {}
    tickets_sold = (
        int(
            db.session.query(func.sum(Order.tickets))
            .filter(Order.concert_id.in_(ids), Order.status.in_(("paid", "settlement")))
            .scalar()
            or 0
        )
        if ids
        else 0
    )
    stats = {
        "concerts_upcoming": sum(1 for c in concerts if c.date >= today),
        "concerts_past": sum(1 for c in concerts if c.date < today),
        "concerts_total": len(concerts),
        "tickets_sold": tickets_sold,
    }
    return render_template(
        "dashboard/home_promoter.html", stats=stats, sold=sold, concerts=concerts
    )


@bp.route("/dashboard/concerts")
@console_required
def concerts():
    q = (request.args.get("q") or "").strip()
    query = Concert.query
    if session.get("role") != "admin":
        user = current_user()
        if user is None:
            abort(403)
        query = query.filter_by(promoter_id=user.id)
    if q:
        query = query.filter(Concert.name.ilike(f"%{q}%"))
    items, page, pages, total = paginate(
        query.order_by(Concert.id.desc()), request.args.get("page", 1)
    )
    sold = sold_map([c.id for c in items]) if items else {}
    return render_template(
        "dashboard/concerts.html",
        rows=items,
        sold=sold,
        q=q,
        page=page,
        pages=pages,
        total=total,
        links=page_links(page, pages),
    )


@bp.route("/dashboard/concerts/<ulid_str>/edit", methods=["GET", "POST"])
@console_required
def concert_edit(ulid_str):
    concert = _own_concert_or_404(ulid_str)
    is_admin = session.get("role") == "admin"
    promoters = (
        User.query.filter_by(role="promoter").order_by(User.username).all()
        if is_admin
        else []
    )
    if request.method == "POST":
        concert.name = (request.form.get("name") or concert.name).strip()
        concert.date = (request.form.get("date") or concert.date).strip()
        concert.venue = (request.form.get("venue") or concert.venue).strip()
        concert.description = (request.form.get("description") or "").strip()
        try:
            concert.quota = int(request.form.get("quota") or concert.quota)
        except ValueError:
            pass
        if is_admin and request.form.get("promoter_id"):
            concert.promoter_id = int(request.form["promoter_id"])
        db.session.commit()
        try:
            stored = _store_poster(
                concert,
                request.files.get("poster"),
                (request.form.get("poster_url") or "").strip(),
            )
            db.session.commit()
        except ValueError:
            db.session.rollback()
            flash("Tautan poster tidak valid.", "error")
            return redirect(url_for("dashboard.concert_edit", ulid_str=concert.id))
        except Exception:
            db.session.rollback()
            flash(
                "Data konser tersimpan, tapi poster dari tautan itu tidak bisa dimuat.",
                "error",
            )
            return redirect(url_for("dashboard.concert_edit", ulid_str=concert.id))
        flash(
            "Konser diperbarui." if not stored else "Konser dan poster diperbarui.",
            "success",
        )
        return redirect(url_for("dashboard.concert_edit", ulid_str=concert.id))
    preview_text = None
    if concert.poster and concert.poster.startswith("uploads/"):
        path = os.path.join(APP_DIR, "public", concert.poster)
        if os.path.isfile(path):
            mime, _ = mimetypes.guess_type(path)
            if not (mime or "").startswith("image/"):
                with open(path, "rb") as handle:
                    preview_text = handle.read(400).decode("utf-8", "replace")
    return render_template(
        "dashboard/concert_form.html",
        concert=concert,
        promoters=promoters,
        form={},
        is_admin=is_admin,
        preview_text=preview_text,
    )


@bp.route("/dashboard/concerts/<ulid_str>/delete", methods=["POST"])
@console_required
def concert_delete(ulid_str):
    concert = _own_concert_or_404(ulid_str)
    Order.query.filter_by(concert_id=concert.id).delete()
    db.session.delete(concert)
    db.session.commit()
    flash("Konser dihapus.", "success")
    return redirect(url_for("dashboard.concerts"))


@bp.route("/dashboard/tickets")
@console_required
def tickets():
    q = (request.args.get("q") or "").strip()
    if q:
        results = (
            db.session.execute(
                text(
                    "SELECT id, ref, user_id, buyer_phone, tickets, status "
                    "FROM orders WHERE ref LIKE :pat ORDER BY id DESC LIMIT 50"
                ),
                {"pat": f"%{q}%"},
            )
            .mappings()
            .all()
        )
        rows = [dict(row) for row in results]
        return render_template(
            "dashboard/tickets.html",
            rows=rows,
            q=q,
            page=1,
            pages=1,
            total=len(rows),
            links=[1],
            raw=True,
        )
    ids = _my_concert_ids()
    query = Order.query
    if session.get("role") != "admin":
        query = (
            query.filter(Order.concert_id.in_(ids))
            if ids
            else query.filter(Order.id < 0)
        )
    items, page, pages, total = paginate(
        query.order_by(Order.created_at.desc(), Order.id.desc()),
        request.args.get("page", 1),
    )
    concerts = {
        c.id: c
        for c in Concert.query.filter(
            Concert.id.in_([o.concert_id for o in items])
        ).all()
    }
    rows = [
        {
            "id": o.id,
            "ref": o.ref,
            "user_id": o.user_id,
            "buyer_phone": o.buyer_phone,
            "tickets": o.tickets,
            "status": o.status,
            "concert": (
                concerts[o.concert_id].name
                if o.concert_id in concerts
                else o.concert_id
            ),
        }
        for o in items
    ]
    return render_template(
        "dashboard/tickets.html",
        rows=rows,
        q="",
        page=page,
        pages=pages,
        total=total,
        links=page_links(page, pages),
        raw=False,
    )


@bp.route("/dashboard/api/concerts/<ulid_str>")
@console_required
def api_concert(ulid_str):
    try:
        concert = db.session.get(Concert, str(ulid.parse(ulid_str)))
    except Exception:
        return jsonify({"error": "Acara tidak ditemukan."}), 404
    if not concert:
        return jsonify({"error": "Acara tidak ditemukan."}), 404
    user = current_user()
    if session.get("role") != "admin" and (
        user is None or concert.promoter_id != user.id
    ):
        return jsonify({"error": "Acara tidak ditemukan."}), 404
    owner = db.session.get(User, concert.promoter_id)
    sold = sold_map([concert.id]).get(concert.id, 0)
    return jsonify(
        {
            "id": concert.id,
            "name": concert.name,
            "date": concert.date,
            "venue": concert.venue,
            "description": concert.description,
            "quota": concert.quota,
            "sold": sold,
            "remaining": max((concert.quota or 0) - sold, 0) if concert.quota else None,
            "promoter": owner.username if owner else "",
            "created": format_created(concert.created_at),
        }
    )


@bp.route("/dashboard/api/tickets/<ref>")
@console_required
def api_ticket(ref):
    order = Order.query.filter_by(ref=ref).first()
    if not order:
        return jsonify({"error": "Pesanan tidak ditemukan."}), 404
    concert = db.session.get(Concert, order.concert_id)
    return jsonify(
        {
            "ref": order.ref,
            "concert": concert.name if concert else order.concert_id,
            "concert_id": order.concert_id,
            "user_id": order.user_id,
            "buyer_phone": order.buyer_phone,
            "tickets": order.tickets,
            "status": order.status,
            "note": order.note,
            "created_at": format_created(order.created_at),
        }
    )
