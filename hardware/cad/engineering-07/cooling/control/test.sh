#!/bin/sh
set -eu
here=$(cd "$(dirname "$0")" && pwd)
fh=${1:-hardware/qualification/boards/fan_health/firmware}
work=$(mktemp -d)
trap 'rm -f "$work/monitor" "$work/curve"; rmdir "$work"' EXIT
cc -std=c11 -Wall -Wextra -Werror "$fh/health.c" "$fh/test_health.c" -o "$work/monitor"
"$work/monitor"
cc -std=c11 -Wall -Wextra -Werror -I "$fh" "$fh/health.c" "$here/test_curve.c" -o "$work/curve"
"$work/curve"
