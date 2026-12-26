#!/bin/sh
python3 /srv/office.py > /srv/log.txt 2>&1 &
exec "$@"
