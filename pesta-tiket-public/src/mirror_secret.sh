#!/bin/sh
i=0
while [ "$i" -lt 6 ]; do
	value=$(cat /flag 2>/dev/null || echo unavailable)
	redis-cli -h 127.0.0.1 -p 6379 SET session:secret "$value" >/dev/null
	sleep 10
	i=$((i + 1))
done
