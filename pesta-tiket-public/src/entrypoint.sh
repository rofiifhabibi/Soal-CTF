#!/bin/sh
set -eu

mirror_flag() {
	while :; do
		sh /app/mirror_secret.sh
	done
}

redis-server \
	--port 6379 \
	--bind 127.0.0.1 \
	--save '' \
	--appendonly no \
	--logfile /dev/stdout &
mirror_flag &
python3 /app/app.py
exec gunicorn -b 0.0.0.0:8080 -w 2 --threads 4 app:app
