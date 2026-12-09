import secrets
from datetime import datetime, timedelta, timezone

from types import SimpleNamespace

import ulid
from flask import (
    Blueprint,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    render_template_string,
    request,
    session,
    url_for,
)
from sqlalchemy import func, text
from sqlalchemy.exc import IntegrityError

from extensions import db
from models import Concert, Notification, NotificationRead, Order, Reset, User
from utils import format_created, make_order_ref, now_wib, page_links

bp = Blueprint("public", __name__)

ROLE_HOMES = {"promoter": "dashboard.home", "admin": "dashboard.home"}

NOTIF_LIFETIME = 10


def _aware(value):
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def _visible_notifications(user):
    now = datetime.now(timezone.utc)
    reads = {
        r.notification_id: r for r in NotificationRead.query.filter_by(user_id=user.id)
    }
    out = []
    for n in Notification.query.filter(
        db.or_(Notification.target_role == user.role, Notification.target_role == "all")
    ).order_by(Notification.created_at.desc()):
        r = reads.get(n.id)
        if r is None:
            out.append((n, None))
        elif (now - _aware(r.read_at)).total_seconds() <= r.lifetime:
            out.append((n, True))
    return out


@bp.route("/notifikasi")
def notifications():
    user = current_user()
    if not user:
        return redirect(url_for("public.login"))
    items = _visible_notifications(user)
    now = datetime.now(timezone.utc)
    fresh = [n for n, state in items if state is None]
    if fresh:
        for n in fresh:
            db.session.add(NotificationRead(notification_id=n.id, user_id=user.id))
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
    return render_template(
        "notifications.html",
        rows=[
            {
                "title": n.title,
                "body": render_template_string(n.body),
                "created": format_created(n.created_at),
            }
            for n, _state in items
        ],
        now=now,
    )


@bp.route("/notification/read")
def notification_read():
    user = current_user()
    if not user:
        return redirect(url_for("public.login"))
    items = _visible_notifications(user)
    now = datetime.now(timezone.utc)
    fresh = [n for n, state in items if state is None]
    if fresh:
        for n in fresh:
            db.session.add(NotificationRead(notification_id=n.id, user_id=user.id))
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
    return jsonify(
        [
            {
                "id": n.id,
                "title": n.title,
                "body": str(render_template_string(n.body)),
                "created": format_created(n.created_at),
                "read": state is not None,
            }
            for n, state in items
        ]
    )


@bp.route("/notification/check")
def notification_check():
    user = current_user()
    if not user:
        return {"count": 0}
    unread = 0
    reads = {
        r.notification_id: r for r in NotificationRead.query.filter_by(user_id=user.id)
    }
    for n in Notification.query.filter(
        db.or_(Notification.target_role == user.role, Notification.target_role == "all")
    ):
        if reads.get(n.id) is None:
            unread += 1
    return {"count": unread}


def role_redirect():
    endpoint = ROLE_HOMES.get(session.get("role"))
    return redirect(url_for(endpoint)) if endpoint else None


def current_user():
    uid = session.get("uid")
    if not uid:
        return None
    return User.query.filter_by(username=uid).first()


def send_reset_link(user):
    now = datetime.now(timezone.utc)
    db.session.add(
        Reset(
            token=secrets.token_urlsafe(24),
            user_id=user.id,
            created_at=now,
            expires_at=now + timedelta(minutes=15),
        )
    )
    db.session.commit()


def consume_reset(user_id):
    record = (
        Reset.query.filter_by(user_id=user_id).order_by(Reset.created_at.desc()).first()
    )
    if not record:
        return None
    expires = record.expires_at
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    db.session.delete(record)
    db.session.commit()
    if expires < datetime.now(timezone.utc):
        return None
    return user_id


def sold_map(concert_ids=None):
    query = db.session.query(Order.concert_id, func.sum(Order.tickets)).filter(
        Order.status.in_(("paid", "settlement"))
    )
    if concert_ids is not None:
        query = query.filter(Order.concert_id.in_(list(concert_ids)))
    return {
        cid: int(total or 0) for cid, total in query.group_by(Order.concert_id).all()
    }


def _cities(concerts):
    cities = {}
    for concert in concerts:
        kota = concert.venue.rsplit(",", 1)[-1].strip()
        cities[kota] = cities.get(kota, 0) + 1
    return cities


@bp.route("/")
def index():
    concerts = Concert.query.order_by(Concert.id).all()
    sold = sold_map()
    return render_template(
        "index.html",
        concerts=concerts,
        sold=sold,
        total_sold=sum(sold.values()),
        cities=_cities(concerts),
    )


@bp.route("/search")
def search():
    if not session.get("uid"):
        return redirect(url_for("public.login"))
    q = (request.args.get("q") or "").strip()
    kota = (request.args.get("kota") or "").strip()
    cities = _cities(Concert.query.order_by(Concert.id).all())
    if q:
        sql = (
            "SELECT * FROM concerts WHERE name LIKE '%" + q + "%' "
            "OR venue LIKE '%" + q + "%' OR description LIKE '%" + q + "%' ORDER BY id"
        )
    else:
        sql = "SELECT * FROM concerts ORDER BY id"
    concerts = [
        SimpleNamespace(**dict(row))
        for row in db.session.execute(text(sql)).mappings().all()
    ]
    if kota:
        concerts = [c for c in concerts if c.venue.lower().endswith(kota.lower())]
    return render_template(
        "search.html", concerts=concerts, sold=sold_map(), q=q, kota=kota, cities=cities
    )


@bp.route("/api/events/<ulid_str>")
def api_event(ulid_str):
    try:
        concert = db.session.get(Concert, str(ulid.parse(ulid_str)))
    except Exception:
        return jsonify({"error": "Acara tidak ditemukan."}), 404
    if not concert:
        return jsonify({"error": "Acara tidak ditemukan."}), 404
    sold = sold_map([concert.id]).get(concert.id, 0)
    quota = concert.quota or 0
    promoter = db.session.get(User, concert.promoter_id)
    return jsonify(
        {
            "id": concert.id,
            "name": concert.name,
            "date": concert.date,
            "venue": concert.venue,
            "description": concert.description,
            "promoter": promoter.username if promoter else "",
            "quota": quota,
            "sold": sold,
            "remaining": max(quota - sold, 0) if quota else None,
            "poster": url_for(
                "static", filename=concert.poster or f"img/posters/{concert.id}.jpeg"
            ),
            "buy_url": url_for("public.buy", ulid_str=concert.id),
        }
    )


@bp.route("/events/<ulid_str>")
def event_detail(ulid_str):
    if not session.get("uid"):
        return redirect(url_for("public.login"))
    try:
        concert = db.session.get(Concert, str(ulid.parse(ulid_str)))
    except Exception:
        abort(404, description="Page not found.")
    if not concert:
        abort(404, description="Page not found.")
    return render_template("event_detail.html")


@bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "")
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        user = User(username=username, email=email, password=password)
        db.session.add(user)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            if User.query.filter_by(username=username).first():
                flash("Nama pengguna itu sudah dipakai. Pilih yang lain.", "error")
            elif User.query.filter_by(email=email).first():
                flash("Email itu sudah dipakai akun lain. Pakai email lain.", "error")
            else:
                flash("Akun ini tidak bisa dibuat. Coba data lain.", "error")
            return render_template("register.html")
        session.clear()
        session["uid"] = user.username
        session["role"] = user.role
        return role_redirect() or redirect(url_for("public.my_tickets"))
    return render_template("register.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        sql = (
            f"SELECT * FROM users WHERE username = '{username}' "
            f"AND password_hash = '{password}'"
        )
        user = db.session.execute(text(sql)).mappings().first()
        if user:
            session.clear()
            session["uid"] = user["username"]
            session["role"] = user["role"]
            return role_redirect() or redirect(url_for("public.my_tickets"))
        flash("Nama pengguna atau kata sandi salah", "error")
    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("public.index"))


@bp.route("/reset", methods=["GET", "POST"])
def reset():
    if request.method == "POST":
        user = User.query.filter_by(
            email=(request.form.get("email") or "").strip()
        ).first()
        if user:
            send_reset_link(user)
            flash("Email telah dikirim.", "success")
            return redirect(url_for("public.login"))
        flash("Email tidak terdaftar.", "error")
        return render_template("reset.html")
    return render_template("reset.html")


@bp.route("/reset/confirm/<int:user_id>", methods=["GET", "POST"])
def reset_confirm(user_id):
    if request.method == "POST":
        user_id = consume_reset(user_id)
        if not user_id:
            flash("Tautan reset ini sudah tidak berlaku.", "error")
            return redirect(url_for("public.login"))
        user = db.session.get(User, user_id)
        if user:
            user.password_hash = request.form.get("password", "")
            db.session.commit()
        flash("Kata sandi diperbarui. Silakan masuk.")
        return redirect(url_for("public.login"))
    return render_template("reset_confirm.html", user_id=user_id)


@bp.route("/events/<ulid_str>/buy", methods=["GET", "POST"])
def buy(ulid_str):
    if not session.get("uid"):
        return redirect(url_for("public.login"))
    try:
        concert = db.session.get(Concert, str(ulid.parse(ulid_str)))
    except Exception:
        abort(404, description="Page not found.")
    if not concert:
        abort(404, description="Page not found.")
    sold = sold_map([concert.id]).get(concert.id, 0)
    quota = concert.quota or 0
    user = current_user()
    context = {
        "concert": concert,
        "sold": sold,
        "remaining": max(quota - sold, 0) if quota else None,
    }
    if request.method == "POST":
        try:
            qty = int(request.form.get("qty", "1"))
        except ValueError:
            qty = 0
        if not 1 <= qty <= 4:
            flash("Pilih 1 sampai 4 tiket.", "error")
            return render_template("buy.html", **context)
        if quota and sold + qty > quota:
            flash(f"Kuota tidak mencukupi. Sisa {max(quota - sold, 0)} tiket.", "error")
            return render_template("buy.html", **context)
        day = now_wib()
        prefix = f"ORD_{concert.id}_{day.day}-{day.month}-{day.year}_"
        seq = (
            db.session.query(func.max(Order.seq))
            .filter(
                Order.concert_id == concert.id,
                Order.ref.startswith(prefix, autoescape=True),
            )
            .scalar()
            or 0
        ) + 1
        for attempt in range(3):
            order = Order(
                ref=make_order_ref(concert.id, day, seq),
                concert_id=concert.id,
                user_id=user.id,
                buyer_phone=request.form.get("buyer_phone") or "",
                tickets=qty,
                status="paid",
                note=request.form.get("note") or None,
                seq=seq,
            )
            db.session.add(order)
            try:
                db.session.commit()
                flash("Pembelian berhasil.", "success")
                return redirect(url_for("public.my_tickets"))
            except IntegrityError:
                db.session.rollback()
                seq += 1
    return render_template("buy.html", **context)


@bp.route("/ticket/<int:order_id>")
def ticket(order_id):
    if not session.get("uid"):
        return redirect(url_for("public.login"))
    order = db.session.get(Order, order_id)
    if not order:
        abort(404, description="Page not found.")
    return jsonify(
        {
            "id": order.id,
            "ref": order.ref,
            "concert_id": order.concert_id,
            "user_id": order.user_id,
            "buyer_phone": order.buyer_phone,
            "tickets": order.tickets,
            "status": order.status,
            "note": order.note,
            "seq": order.seq,
            "created": format_created(order.created_at),
        }
    )


@bp.route("/my")
def my_tickets():
    user = current_user()
    if not user:
        return redirect(url_for("public.login"))
    query = Order.query.filter_by(user_id=user.id).order_by(
        Order.created_at.desc(), Order.id.desc()
    )
    total = query.count()
    pages = max(1, -(-total // 10))
    try:
        page = int(request.args.get("page", 1))
    except (TypeError, ValueError):
        page = 1
    page = min(max(page, 1), pages)
    offset = (page - 1) * 10
    orders = query.limit(10).offset(offset).all()
    concerts = {
        c.id: c
        for c in Concert.query.filter(
            Concert.id.in_([o.concert_id for o in orders])
        ).all()
    }
    rows = []
    for number, order in enumerate(orders, start=offset + 1):
        concert = concerts.get(order.concert_id)
        rows.append(
            {
                "no": number,
                "name": concert.name if concert else order.concert_id,
                "tickets": order.tickets,
                "created": format_created(order.created_at),
                "id": order.id,
            }
        )
    return render_template(
        "my.html",
        rows=rows,
        total=total,
        page=page,
        pages=pages,
        page_links=page_links(page, pages),
        first_row=offset + 1 if orders else 0,
        last_row=offset + len(orders),
    )
