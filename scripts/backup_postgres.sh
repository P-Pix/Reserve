#!/bin/sh
# Run from the project root against your dedicated Compose instance.
# The resulting archive is NOT encrypted. Protect or encrypt it immediately.
set -eu
umask 077

if [ "$#" -ne 1 ]; then
    printf '%s\n' 'Usage: scripts/backup_postgres.sh /protected/path/reserve.dump' >&2
    exit 2
fi

output=$1
if [ -e "$output" ] || [ -L "$output" ]; then
    printf '%s\n' 'Destination already exists; refusing overwrite.' >&2
    exit 1
fi

temporary=$(mktemp -- "${output}.tmp.XXXXXX")
trap 'rm -f -- "$temporary"' EXIT
trap 'exit 1' HUP INT TERM

docker compose exec -T db pg_dump -U reserve -d reserve --format=custom --schema=reserve > "$temporary"
# This only verifies archive readability, not a successful restoration.
docker compose exec -T db pg_restore --list < "$temporary" > /dev/null

# Same filesystem; atomic creation without replacing an existing backup.
ln -T -- "$temporary" "$output"
sha256sum -- "$output"
printf '%s\n' 'Archive created. Encrypt, protect and verify by restoring to a separate instance.'
