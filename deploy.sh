#!/bin/bash
# Deploy script untuk CTF SQLi + Cloudflare Tunnel
# Usage: ./deploy.sh

set -e

echo "🚀 Deploy CTF SQLi Challenge"

# 1. Check .env
if [[ ! -f .env ]]; then
    echo "📝 Membuat .env dari .env.example..."
    cp .env.example .env
    echo "⚠️  EDIT .env DULU (DB_PASS, WEB_PORT), lalu jalankan script lagi."
    exit 1
fi

# Load env
source .env

echo "📦 Config:"
echo "   DB_PASS: ${DB_PASS:0:4}****"
echo "   WEB_PORT: ${WEB_PORT:-8080}"

# 2. Build & start
echo "🔨 Build & start containers..."
docker compose up -d --build

# 3. Wait for DB ready
echo "⏳ Tunggu DB ready..."
sleep 5

# 4. Test koneksi
echo "🔍 Test koneksi web..."
if curl -sf "http://localhost:${WEB_PORT:-8080}" > /dev/null; then
    echo "✅ Web jalan di http://localhost:${WEB_PORT:-8080}"
else
    echo "❌ Web belum siap, cek: docker compose logs web"
    exit 1
fi

echo ""
echo "✅ Deploy selesai!"
echo ""
echo "📋 Next steps:"
echo "   1. Setup Cloudflare Tunnel (lihat cloudflared-config.yml)"
echo "   2. Ganti <TUNNEL_ID_HERE> dan ctf.domainmu.com"
echo "   3. Jalankan: cloudflared tunnel run ctf-sqli"
echo ""
echo "🧪 Test SQLi:"
echo "   Username: admin' --"
echo "   Password: [kosongkan]"
echo "   Flag ada di my-account.php (role=admin)"