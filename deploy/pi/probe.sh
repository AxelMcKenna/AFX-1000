#!/usr/bin/env bash
# M1 feasibility probe for docs/deck.md. Everything lands in one report file.
set -uo pipefail

ROOT=$(cd "$(dirname "$0")/../.." && pwd)
BUILD=$ROOT/build
REPORT=$BUILD/afx-probe.txt
TESTS='^(engine|tempo|parity|isolator|scene|reverb_down|reverb_up|engine_reverb|engine_drums|spiral_storage|engine_release|shared_drums|sampler|xpad|card_storage|card_settings|hardware_calibration|embedded_memory)$'
WARN=(-O2 -std=c++20 -Wall -Wextra -Wpedantic)

usage() {
    cat <<USAGE
usage: deploy/pi/probe.sh setup                      install, build, test, benchmark, record the system
       deploy/pi/probe.sh soak [minutes] [frames]    play through the engine, default 30 minutes at 256
       deploy/pi/probe.sh touch                      finger test on the touchscreen
Run as the desktop user, not with sudo. Results are added to build/afx-probe.txt.
USAGE
    exit 2
}

say() { echo "$*" | tee -a "$REPORT"; }
section() { say "" && say "== $* =="; }
# Record a command's output and carry on if it is missing or fails.
record() {
    say "\$ $*"
    "$@" 2>&1 | tee -a "$REPORT"
    local status=${PIPESTATUS[0]}
    [ "$status" -eq 0 ] || say "(exit $status)"
    return "$status"
}
verdict() {
    if [ "$1" -eq 0 ]; then say "PASS  $2"; else say "FAIL  $2"; fi
}
memory_used_mb() { awk '/^MemTotal/{t=$2} /^MemAvailable/{a=$2} END{print int((t-a)/1024)}' /proc/meminfo; }
throttled() { vcgencmd get_throttled 2>/dev/null | cut -d= -f2; }
temperature() { vcgencmd measure_temp 2>/dev/null | cut -d= -f2; }
# Sum of the ERR column over every running node, from pw-top's second snapshot.
pipewire_errors() {
    timeout 10 pw-top -b -n 2 2>/dev/null |
        awk '$1=="S" && $2=="ID"{sum=0} $1=="R" && $9 ~ /^[0-9]+$/{sum+=$9} END{print sum+0}'
}
flx4_card() { pactl list cards short 2>/dev/null | awk '/FLX4/{print $2; exit}'; }

record_system() {
    section "System"
    say "model: $(tr -d '\0' 2>/dev/null </proc/device-tree/model || echo unknown)"
    # shellcheck disable=SC1091
    say "os: $(. /etc/os-release && echo "$PRETTY_NAME"), kernel $(uname -rm)"
    say "commit: $(git -C "$ROOT" rev-parse --short HEAD)"
    say "session: ${XDG_SESSION_TYPE:-unknown}, governor: $(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || echo unknown), rtprio limit: $(ulimit -r)"
    # shellcheck disable=SC2016
    record dpkg-query -W -f '${Package} ${Version}\n' mixxx pipewire pipewire-jack wireplumber libsdl3-0
    say "memory used: $(memory_used_mb) MB, temperature: $(temperature), throttled: $(throttled)"
    record free -m
}

record_audio() {
    section "PipeWire and FLX4"
    record pw-metadata -n settings
    record aplay -l
    local id
    for id in /proc/asound/card*/stream0; do
        # Lists the channel counts and sample rates the controller really offers.
        grep -q FLX4 "$id" 2>/dev/null && record cat "$id"
    done
    local card
    card=$(flx4_card)
    if [ -z "$card" ]; then
        say "FLX4 not found: plug it in and run setup again"
        return
    fi
    say "\$ pactl list cards (FLX4 only)"
    pactl list cards | awk -v RS= '/FLX4/' | tee -a "$REPORT"
    record pw-link -io
    record amidi -l
}

setup() {
    local sudo=sudo packages
    [ "$EUID" -eq 0 ] && sudo=
    packages=(build-essential cmake git pkg-config libjack-jackd2-dev pipewire-jack pipewire-bin
        wireplumber pulseaudio-utils alsa-utils mixxx)
    if ! { $sudo apt-get update && $sudo apt-get install -y "${packages[@]}"; }; then
        say "package install failed"
        exit 1
    fi
    # Separate, because Debian 12 has no SDL3 and the audio probe does not need it.
    $sudo apt-get install -y libsdl3-dev || say "libsdl3-dev is not available: the touch test cannot be built"

    record_system
    record_audio

    section "Build"
    if ! { cmake -S "$ROOT" -B "$BUILD" -DCMAKE_BUILD_TYPE=Release && cmake --build "$BUILD" --parallel 2; }; then
        say "FAIL  engine build"
        exit 1
    fi
    # -isystem: the engine headers have existing warnings that would hide new ones.
    # shellcheck disable=SC2046
    g++ "${WARN[@]}" -isystem "$ROOT/include" "$ROOT/deploy/pi/spike_jack.cpp" "$BUILD/librmx_core.a" \
        $(pkg-config --cflags --libs jack) -o "$BUILD/afx_spike_jack"
    verdict $? "audio spike build"
    if pkg-config --exists sdl3; then
        # shellcheck disable=SC2046
        g++ "${WARN[@]}" "$ROOT/deploy/pi/spike_touch.cpp" $(pkg-config --cflags --libs sdl3) \
            -o "$BUILD/afx_spike_touch"
        verdict $? "touch spike build"
    fi

    section "Engine tests"
    record ctest --test-dir "$BUILD" --output-on-failure -R "$TESTS"
    verdict $? "18 engine tests"

    section "Benchmark (128 frames)"
    record "$BUILD/rmx_benchmark" 2000
    local worst
    worst=$(grep '^Worst p99' "$REPORT" | tail -1 | grep -o '[0-9.]*%' | head -1)
    awk -v p="${worst%\%}" 'BEGIN{exit !(p != "" && p < 25)}'
    verdict $? "worst p99 ${worst:-missing}, limit 25%"
    say "temperature: $(temperature), throttled: $(throttled)"
    echo "Report: $REPORT"
}

soak() {
    local minutes=${1:-30} frames=${2:-256} card profile log spike minute errors
    [ -x "$BUILD/afx_spike_jack" ] || { echo "run setup first" && exit 1; }
    section "Soak: $minutes minutes at $frames frames, $(date -u +%FT%TZ)"
    card=$(flx4_card)
    if [ -n "$card" ]; then
        profile=$(pactl list cards | awk -v RS= '/FLX4/' | awk -F': ' '/Active Profile/{print $2}')
        say "FLX4 profile was '$profile', switching to pro-audio"
        record pactl set-card-profile "$card" pro-audio
        sleep 2
    fi
    pw-metadata -n settings 0 clock.force-rate 48000 >/dev/null
    pw-metadata -n settings 0 clock.force-quantum "$frames" >/dev/null
    log=$(mktemp)
    # exec, so that $! is the spike itself and receives the signals below.
    (exec pw-jack "$BUILD/afx_spike_jack" --scene 1) >"$log" 2>&1 &
    spike=$!
    # shellcheck disable=SC2064
    trap "kill $spike 2>/dev/null; rm -f '$log'
          pw-metadata -n settings 0 clock.force-quantum 0 >/dev/null
          pw-metadata -n settings 0 clock.force-rate 0 >/dev/null" EXIT
    sleep 3
    if ! kill -0 "$spike" 2>/dev/null; then
        tee -a "$REPORT" <"$log"
        exit 1
    fi
    cat <<STEPS

The engine is running with the Echo scene on. In another terminal: pw-jack mixxx
  Sound Hardware: API "JACK Audio Connection Kit", 48000 Hz,
  Main = afx-1000 channels 1-2, Headphones = afx-1000 channels 3-4.
  Do not pick the FLX4 itself, or the master plays dry and wet together.
Play two decks with key lock on.
STEPS
    read -rp "Press Enter when both decks are playing... "
    errors=$(pipewire_errors)
    kill -USR1 "$spike"
    for ((minute = 1; minute <= minutes; ++minute)); do
        sleep 60
        kill -0 "$spike" 2>/dev/null || break
        say "minute $minute: memory $(memory_used_mb) MB, temperature $(temperature), throttled $(throttled)"
    done

    local memory links direct final
    memory=$(memory_used_mb)
    errors=$(($(pipewire_errors) - errors))
    links=$(pw-link -l)
    say "$(ps -C mixxx -o comm,rss,pcpu 2>/dev/null)"
    say "\$ pw-top" && timeout 10 pw-top -b -n 2 2>&1 | tee -a "$REPORT"
    say "\$ pw-link -l" && say "$links"
    kill -INT "$spike" 2>/dev/null
    wait "$spike"
    tee -a "$REPORT" <"$log"

    final=$(grep '^final' "$log")
    value() { sed -n "s/.* $1=\([0-9.]*\).*/\1/p" <<<"$final"; }
    direct=$(awk '/^[^ ]/{device=/FLX4.*playback/} device && /\|<-/ && !/afx-1000:/' <<<"$links")
    section "Soak result"
    [ "$minute" -gt "$minutes" ]
    verdict $? "ran for all $minutes minutes"
    awk -v a="$(value peak_in_1-2)" -v b="$(value peak_in_3-4)" 'BEGIN{exit !(a > 0 && b > 0)}'
    verdict $? "audio arrived on 1-2 (peak $(value peak_in_1-2)) and 3-4 (peak $(value peak_in_3-4))"
    [ "$(value frames)" = "$frames" ]
    verdict $? "buffer was $(value frames) frames, wanted $frames"
    [ "$(value xruns)" = 0 ] && [ "$(value missed_cycles)" = 0 ] && [ "$(value over_deadline)" = 0 ]
    verdict $? "xruns $(value xruns), missed cycles $(value missed_cycles), late callbacks $(value over_deadline), worst callback $(value worst_callback)%"
    [ "$errors" -eq 0 ]
    verdict $? "PipeWire counted $errors errors across the engine, Mixxx and the FLX4"
    [ -z "$direct" ]
    verdict $? "nothing but afx-1000 feeds the FLX4 ${direct:+(found $direct)}"
    [ "$(throttled)" = 0x0 ]
    verdict $? "throttled $(throttled)"
    [ "$memory" -lt 2048 ]
    verdict $? "memory in use $memory MB, limit 2048"
    local dropouts cue
    read -rp "Did you hear any dropouts? (y/n) " dropouts
    read -rp "Did headphone cue work independently of the master? (y/n) " cue
    say "listener: dropouts heard '$dropouts', independent cue '$cue'"
    echo "Report: $REPORT"
}

touch_test() {
    [ -x "$BUILD/afx_spike_touch" ] || { echo "run setup first; it needs libsdl3-dev" && exit 1; }
    section "Touch, $(date -u +%FT%TZ)"
    echo "Hold five fingers down, move them separately, then lift them. Ends after 30 seconds."
    DISPLAY=${DISPLAY:-:0} record "$BUILD/afx_spike_touch" --seconds 30
}

[ $# -ge 1 ] || usage
command=$1
shift
case $command in
setup | soak | touch) mkdir -p "$BUILD" ;;
*) usage ;;
esac
case $command in
setup) setup ;;
soak) soak "$@" ;;
touch) touch_test ;;
esac
