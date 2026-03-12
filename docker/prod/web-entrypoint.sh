#!/bin/sh
set -e

/wait-for-host.sh redis 6379

exec "$@"
