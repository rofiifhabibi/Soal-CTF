from datetime import datetime, timezone

from extensions import db


def _utcnow():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="fan")
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)

    def __init__(self, password=None, **fields):
        known = {column.key for column in self.__table__.columns} - {"id"}
        super().__init__(
            **{key: value for key, value in fields.items() if key in known}
        )
        if password is not None:
            self.password_hash = password

    def check_password(self, password):
        return self.password_hash == password


class Concert(db.Model):
    __tablename__ = "concerts"

    id = db.Column(db.String(26), primary_key=True)
    name = db.Column(db.String(160), nullable=False)
    date = db.Column(db.String(10), nullable=False)
    venue = db.Column(db.String(160), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    quota = db.Column(db.Integer, nullable=False, default=0)
    poster = db.Column(db.String(255))
    promoter_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)


class Order(db.Model):
    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    ref = db.Column(db.String(80), unique=True, nullable=False, index=True)
    concert_id = db.Column(
        db.String(26), db.ForeignKey("concerts.id"), nullable=False, index=True
    )
    buyer_phone = db.Column(db.String(40), nullable=False, default="")
    tickets = db.Column(db.Integer, nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default="paid")
    note = db.Column(db.Text)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    seq = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)


class Reset(db.Model):
    __tablename__ = "resets"

    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(80), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)
    expires_at = db.Column(db.DateTime(timezone=True), nullable=False)


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    target_role = db.Column(db.String(20), nullable=False, index=True)
    title = db.Column(db.String(160), nullable=False)
    body = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)


class NotificationRead(db.Model):
    __tablename__ = "notification_reads"
    __table_args__ = (
        db.UniqueConstraint("notification_id", "user_id", name="uq_notif_read"),
    )

    id = db.Column(db.Integer, primary_key=True)
    notification_id = db.Column(
        db.Integer, db.ForeignKey("notifications.id"), nullable=False, index=True
    )
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    read_at = db.Column(db.DateTime(timezone=True), nullable=False, default=_utcnow)
    lifetime = db.Column(db.Integer, nullable=False, default=10)
