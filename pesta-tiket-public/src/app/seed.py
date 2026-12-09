import os
import secrets
import shutil
from datetime import datetime, timedelta, timezone

import ulid

from extensions import db
from models import Concert, Order, User
from utils import make_order_ref

APP_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUPS = os.path.join(APP_DIR, "backups")

POSTER_SOURCES = [
    "1.jpeg",
    "2.jpeg",
    "3.jpeg",
    "4.jpeg",
    "5.jpeg",
    "6.jpeg",
]

CONCERTS = [
    {
        "name": "Rizky Febian: Live Music Performance",
        "date": "2024-09-07",
        "venue": "JIEXPO Kemayoran, Jakarta",
        "description": "Listing pertama kami. Satu panggung, satu mimpi besar, dan malam "
        "yang masih dibicarakan penonton Jakarta.",
        "promoter": "promotersrs",
        "quota": 5000,
        "created_at": datetime(2024, 2, 20, 2, 0, tzinfo=timezone.utc),
    },
    {
        "name": "Konser Musik Spektakuler: Malam Gemilang Bintang",
        "date": "2024-12-15",
        "venue": "Lapangan Bintang International, Jakarta",
        "description": "Tembaga dan sikat drum di bawah langit terbuka. Dua sesi, satu "
        "cakrawala, dan udara malam yang hangat.",
        "promoter": "promoterdua",
        "quota": 180,
        "created_at": datetime(2024, 7, 15, 2, 0, tzinfo=timezone.utc),
    },
    {
        "name": "Goodbye National Exam 2015",
        "date": "2015-04-16",
        "venue": "Foundry 8, SCBD, Jakarta",
        "description": "Malam penutup ujian nasional: panggung terbuka untuk warga "
        "Jabodebek.",
        "promoter": "promoterdua",
        "quota": 800,
        "created_at": datetime(2024, 11, 9, 2, 0, tzinfo=timezone.utc),
    },
    {
        "name": "The Title",
        "date": "2026-02-21",
        "venue": "No Place Boulevard, Jakarta",
        "description": "Lagu-lagu hangat setelah buka puasa: malam ramah keluarga dengan "
        "tausiyah di antara sesi.",
        "promoter": "promoterdua",
        "quota": 1500,
        "created_at": datetime(2025, 3, 21, 2, 0, tzinfo=timezone.utc),
    },
    {
        "name": "Artefac Uns Closing Ceremony",
        "date": "2024-10-11",
        "venue": "Pamedan Mangkunegaran, Surabaya",
        "description": "Dangdut koplo menjelang senja. Bawa keluarga, warung menyiapkan "
        "sisanya.",
        "promoter": "promoterdua",
        "quota": 600,
        "created_at": datetime(2025, 7, 5, 2, 0, tzinfo=timezone.utc),
    },
    {
        "name": "Rossa: Here I Am Concert",
        "date": "2025-05-23",
        "venue": "Jakarta",
        "description": "Tiga panggung, tiga puluh penampil, satu akhir pekan. Festival yang "
        "membuka musim 2026.",
        "promoter": "promoterdua",
        "quota": 3000,
        "created_at": datetime(2025, 11, 1, 2, 0, tzinfo=timezone.utc),
    },
]

DAY_BUYERS = [
    (1, "Agus Prasetyo", "agus.prasetyo@gmail.com", "081234551001", 2, "paid"),
    (2, "Dewi Lestari", "dewi.lestari@yahoo.com", "081234551002", 1, "paid"),
    (3, "Rizky Ramadhan", "rizky.rmdhn@outlook.com", "081234551003", 4, "paid"),
    (4, "Siti Aminah", "siti.aminah@gmail.com", "081234551004", 1, "pending"),
    (5, "Bambang Wijaya", "bambang.wijaya@gmail.com", "081234551005", 2, "paid"),
    (6, "Nurul Hidayah", "nurul.hdy@gmail.com", "081234551006", 3, "paid"),
    (7, "Fajar Nugroho", "fajar.nugroho@proton.me", "081234551007", 1, "paid"),
    (8, "Rina Marlina", "rina.marlina@yahoo.com", "081234551008", 2, "settlement"),
    (9, "Tono Sutrisno", "tono.sutrisno@gmail.com", "081234551009", 1, "paid"),
    (10, "Maya Anggraini", "maya.anggraini@gmail.com", "081234551010", 4, "paid"),
    (11, "Yusuf Maulana", "yusuf.maulana@outlook.com", "081234551011", 2, "paid"),
    (12, "Lina Kartika", "lina.kartika@gmail.com", "081234551012", 1, "pending"),
    (13, "Andre Kurniawan", "andre.kurniawan@gmail.com", "081234551013", 3, "paid"),
    (15, "Putri Ayunda", "putri.ayunda@gmail.com", "081234551015", 2, "paid"),
    (16, "Hendra Gunawan", "hendra.gunawan@yahoo.com", "081234551016", 1, "paid"),
    (17, "Wulan Sari", "wulan.sari@gmail.com", "081234551017", 2, "paid"),
    (18, "Bayu Firmansyah", "bayu.firmansyah@gmail.com", "081234551018", 4, "paid"),
    (19, "Citra Kirana", "citra.kirana@outlook.com", "081234551019", 1, "paid"),
    (20, "Eko Prabowo", "eko.prabowo@gmail.com", "081234551020", 2, "pending"),
]

OTHER_ORDERS = [
    (1, "12-1-2026", 3),
    (1, "18-1-2026", 3),
    (1, "2-2-2026", 4),
    (2, "9-1-2026", 2),
    (2, "23-1-2026", 3),
    (2, "14-2-2026", 4),
    (3, "5-2-2026", 3),
    (3, "19-2-2026", 4),
    (3, "12-3-2026", 2),
    (4, "6-2-2026", 3),
    (4, "27-2-2026", 3),
    (4, "20-3-2026", 4),
    (5, "16-1-2026", 2),
    (5, "30-1-2026", 2),
    (5, "6-3-2026", 3),
]

OTHER_NAMES = [
    "Gita Savitri",
    "Ilham Pratama",
    "Sari Puspita",
    "Dian Permata",
    "Raka Aditya",
    "Vina Melinda",
    "Adit Wibowo",
    "Kirana Ayu",
    "Bagas Saputra",
    "Melati Rahayu",
    "Dimas Anggara",
    "Ayu Ting Ting",
    "Reza Aditya",
    "Fitri Handayani",
    "Galih Rastra",
    "Nadia Zahra",
    "Oscar Pratama",
    "Tania Simatupang",
    "Wibi Santoso",
    "Zahra Amelia",
    "Indra Lesmana",
    "Karin Wijaya",
    "Lukman Hakim",
    "Mira Susanti",
    "Nanda Pratama",
    "Okta Via",
    "Pandu Prakoso",
    "Qori Anandra",
    "Rudi Hartono",
    "Sinta Bella",
    "Tomi Hariyanto",
    "Umi Kulsum",
    "Vero Nikolas",
    "Wina Oktaviani",
    "Yoga Pratama",
    "Zaki Ibrahim",
    "Annisa Rahmawati",
    "Bagus Winarno",
    "Cindy Oktaviani",
    "David Simbolon",
    "Elsa Larasati",
    "Farhan Maulana",
    "Gina Adhisti",
    "Hariyanto Saputra",
    "Ika Yuliana",
]

DAY_SEQUENCE = [
    "paid",
    "paid",
    "pending",
    "paid",
    "settlement",
    "paid",
    "paid",
    "pending",
    "paid",
    "paid",
    "settlement",
    "paid",
    "pending",
    "paid",
]

PRIZE_DAY = "3-2-2026"
PRIZE_TIME = datetime(2026, 2, 3, 10, 20, tzinfo=timezone.utc)
DAY_START = datetime(2026, 2, 3, 1, 0, tzinfo=timezone.utc)


def _day_start(day):
    d, m, y = (int(part) for part in day.split("-"))
    return datetime(y, m, d, 2, 0, tzinfo=timezone.utc)


def _fan_username(name):
    return name.lower().replace(" ", ".")


def _write_backups(total, c1_id):
    os.makedirs(BACKUPS, exist_ok=True)
    with open(os.path.join(BACKUPS, "tiket-2026-02-03.csv"), "w") as handle:
        handle.write("ref,buyer,tickets,status\n")
        for seq, name, email, phone, tickets, status in DAY_BUYERS[:5]:
            handle.write(f"ORD_{c1_id}_{PRIZE_DAY}_{seq},{name},{tickets},{status}\n")
    with open(os.path.join(BACKUPS, "ringkasan-2026-02.txt"), "w") as handle:
        handle.write(f"Total pesanan: {total}\n")


def ensure_seed():
    if db.session.query(User).count():
        first = Concert.query.order_by(Concert.created_at).first()
        _write_backups(db.session.query(Order).count(), first.id if first else "?")
        return
    _seed_database()


def _seed_database():
    users = [
        User(
            username="admin",
            email="bunnyFluff0562@pestatiket.internal",
            password=os.environ.get("ADMIN_PASSWORD", "AdminPass1!"),
            role="admin",
        ),
        User(
            username="kiosk01",
            email="kiosk01@pestatiket.internal",
            password=secrets.token_urlsafe(32),
            role="admin",
        ),
        User(
            username="kiosk02",
            email="kiosk02@pestatiket.internal",
            password=secrets.token_urlsafe(32),
            role="admin",
        ),
        User(
            username="promotersrs",
            email="srs@pestatiket.com",
            password=os.environ.get("PROMOTER_PASSWORD", "PromoterPass1!"),
            role="promoter",
        ),
        User(
            username="promoterdua",
            email="dua@pestatiket.com",
            password=os.environ.get("PROMOTER2_PASSWORD", "Promoter2Pass1!"),
            role="promoter",
        ),
        User(
            username="budi", email="budi@example.com", password="FanPass1!", role="fan"
        ),
        User(
            username="sari", email="sari@example.com", password="FanPass1!", role="fan"
        ),
        User(
            username="rinjani",
            email="rinjani@example.com",
            password="FanPass1!",
            role="fan",
        ),
    ]
    for seq, name, email, phone, tickets, status in DAY_BUYERS:
        users.append(
            User(
                username=_fan_username(name),
                email=email,
                password=secrets.token_urlsafe(16),
                role="fan",
            )
        )
    for name in OTHER_NAMES:
        users.append(
            User(
                username=_fan_username(name),
                email=name.lower().replace(" ", ".") + "@gmail.com",
                password=secrets.token_urlsafe(16),
                role="fan",
            )
        )
    db.session.add_all(users)
    db.session.flush()
    owners = {user.username: user.id for user in users}

    poster_dir = os.path.join(APP_DIR, "public", "img", "posters")
    concerts = []
    for spec, poster_source in zip(CONCERTS, POSTER_SOURCES):
        concert_id = ulid.new().str
        concert = Concert(
            id=concert_id,
            name=spec["name"],
            date=spec["date"],
            venue=spec["venue"],
            description=spec["description"],
            quota=spec["quota"],
            poster=f"img/posters/{concert_id}.jpeg",
            promoter_id=owners[spec["promoter"]],
            created_at=spec["created_at"],
        )
        shutil.copyfile(
            os.path.join(poster_dir, poster_source),
            os.path.join(APP_DIR, "public", concert.poster),
        )
        concerts.append(concert)
    db.session.add_all(concerts)
    db.session.flush()
    c1 = min(concerts, key=lambda c: c.created_at)

    db.session.add(
        Order(
            ref=make_order_ref(c1.id, PRIZE_TIME, 14),
            concert_id=c1.id,
            buyer_phone="0215550114",
            tickets=1,
            status="settlement",
            note="Test purposes",
            user_id=owners["admin"],
            seq=14,
            created_at=PRIZE_TIME,
        )
    )
    for seq, name, email, phone, tickets, status in DAY_BUYERS:
        created = DAY_START + timedelta(minutes=seq)
        db.session.add(
            Order(
                ref=make_order_ref(c1.id, created, seq),
                concert_id=c1.id,
                buyer_phone=phone,
                tickets=tickets,
                status=status,
                user_id=owners[_fan_username(name)],
                seq=seq,
                created_at=created,
            )
        )
    n = 0
    for idx, day, count in OTHER_ORDERS:
        concert = concerts[idx]
        for seq in range(1, count + 1):
            name = OTHER_NAMES[n % len(OTHER_NAMES)]
            n += 1
            created = _day_start(day) + timedelta(minutes=n)
            db.session.add(
                Order(
                    ref=make_order_ref(concert.id, created, seq),
                    concert_id=concert.id,
                    buyer_phone="0812" + f"{34550000 + n:08d}",
                    tickets=1 + (n % 4),
                    status=DAY_SEQUENCE[n % len(DAY_SEQUENCE)],
                    user_id=owners[_fan_username(name)],
                    seq=seq,
                    created_at=created,
                )
            )

    db.session.commit()
    _write_backups(db.session.query(Order).count(), c1.id)
