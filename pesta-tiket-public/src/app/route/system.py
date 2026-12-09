import os
from datetime import datetime, timezone

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Notification, User
from route.dashboard import BACKUPS, admin_required
from utils import format_created, page_links, paginate

bp = Blueprint("system", __name__)


@bp.route("/dashboard/users")
@admin_required
def users():
    q = (request.args.get("q") or "").strip()
    query = User.query
    if q:
        query = query.filter(User.username.ilike(f"%{q}%"))
    items, page, pages, total = paginate(
        query.order_by(User.id), request.args.get("page", 1)
    )
    return render_template(
        "dashboard/users.html",
        rows=items,
        q=q,
        page=page,
        pages=pages,
        total=total,
        links=page_links(page, pages),
    )


@bp.route("/dashboard/users/new", methods=["GET", "POST"])
@admin_required
def user_new():
    if request.method == "POST":
        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip()
        password = request.form.get("password") or ""
        if not username or not email or not password:
            flash("Nama pengguna, email, dan kata sandi wajib diisi.", "error")
            return render_template(
                "dashboard/user_form.html", user=None, form=request.form
            )
        user = User(
            username=username,
            email=email,
            password=password,
            role=request.form.get("role") or "fan",
        )
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Nama pengguna itu sudah dipakai. Pilih yang lain.", "error")
            return render_template(
                "dashboard/user_form.html", user=None, form=request.form
            )
        flash("Pengguna dibuat.", "success")
        return redirect(url_for("system.users"))
    return render_template("dashboard/user_form.html", user=None, form={})


@bp.route("/dashboard/users/<int:user_id>/edit", methods=["GET", "POST"])
@admin_required
def user_edit(user_id):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    if request.method == "POST":
        user.username = (request.form.get("username") or user.username).strip()
        user.email = (request.form.get("email") or user.email).strip()
        user.role = request.form.get("role") or user.role
        password = request.form.get("password") or ""
        if password:
            user.password_hash = User(password=password).password_hash
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            flash("Nama pengguna itu sudah dipakai. Pilih yang lain.", "error")
            return render_template(
                "dashboard/user_form.html", user=user, form=request.form
            )
        flash("Pengguna diperbarui.", "success")
        return redirect(url_for("system.users"))
    return render_template("dashboard/user_form.html", user=user, form={})


@bp.route("/dashboard/users/<int:user_id>/delete", methods=["POST"])
@admin_required
def user_delete(user_id):
    user = db.session.get(User, user_id)
    if not user:
        abort(404)
    admins = User.query.filter_by(role="admin").count()
    identity = {session.get("uid")}
    if user.username in identity or (user.role == "admin" and admins <= 1):
        flash("Akun ini tidak bisa dihapus.", "error")
        return redirect(url_for("system.users"))
    db.session.delete(user)
    db.session.commit()
    flash("Pengguna dihapus.", "success")
    return redirect(url_for("system.users"))


NOTIF_TARGETS = {"fan", "promoter", "all"}


@bp.route("/dashboard/notifications", methods=["GET", "POST"])
@admin_required
def notifications():
    if request.method == "POST":
        target = request.form.get("target") or ""
        title = (request.form.get("title") or "").strip()
        body = request.form.get("message") or ""
        if target not in NOTIF_TARGETS or not title or not body:
            flash("Target, judul, dan pesan wajib diisi.", "error")
            return render_template("dashboard/notifications.html")
        db.session.add(Notification(target_role=target, title=title, body=body))
        db.session.commit()
        flash("Notifikasi berhasil dikirim!", "success")
        return redirect(url_for("system.notifications"))
    return render_template("dashboard/notifications.html")


@bp.route("/dashboard/backups")
@admin_required
def backups():
    files = []
    if os.path.isdir(BACKUPS):
        for name in sorted(os.listdir(BACKUPS)):
            if name.startswith("."):
                continue
            path = os.path.join(BACKUPS, name)
            if not os.path.isfile(path):
                continue
            stat = os.stat(path)
            files.append(
                {
                    "name": name,
                    "size": stat.st_size,
                    "modified": format_created(
                        datetime.fromtimestamp(stat.st_mtime, timezone.utc)
                    ),
                }
            )
    return render_template("dashboard/backups.html", files=files)


@bp.route("/dashboard/backups/download")
@admin_required
def backup_download():
    if b".." in request.query_string or b"/" in request.query_string:
        abort(404)
    namefile = request.args.get("name", "")
    path = os.path.join(BACKUPS, namefile)
    if not os.path.isfile(path):
        abort(404)
    return send_file(path)


@bp.route("/dashboard/api/users/<int:user_id>")
@admin_required
def api_user(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return {"error": "Pengguna tidak ditemukan."}, 404
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "created": format_created(user.created_at),
    }
