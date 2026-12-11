#!/usr/bin/env bash
# Local build wrapper for sid-noel. `./build.sh ci` is the single local gate.
# (This is build.sh, not build, because build/ is the gitignored artefact directory.)
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"
VENV_DIR="${VENV_DIR:-$ROOT_DIR/.venv}"
USE_VENV=1
HOSTED=0
COMMAND=""
VERBOSE=0
ARGS=()

usage() {
    cat <<'USAGE'
Usage: ./build.sh [command] [options] [-- extra args for the command]

Running ./build.sh with no command is equivalent to: ./build.sh ci

Commands:
  ci         Everything CI would run, locally: install, ruff, node --check, pytest (the single gate)
  install    Create the virtual environment and install the dev dependencies (Python and tools/ Node check)
  lint       ruff check, node --check on tools/*.mjs, bash -n on shell scripts
  test       pytest (marker-filtered; see below)
  coverage   pytest with branch coverage report (coverage.xml, terminal)
  render     Full cycle: music/cycle.py (+ export to music/sidwave/) -> tools/render_stream.mjs -> build/cycle.reu (needs ../sidwave and node)
  preview    Host emulation of build/cycle.reu to build/cycle.wav (needs the render extra)
  package    tools/package_release.sh (PRG + REU + cfg + checksums + zip)
  clean      Remove build/, dist/, coverage output and caches (never capture/out or art/out)
  help       Show this text

Options:
  --hosted           Run what a hosted CI runner can run: skip tests marked render, capture, hardware, slow
  --python PATH      Python executable used to create the venv (default python3, or $PYTHON_BIN)
  --venv PATH        Virtualenv directory (default .venv)
  --no-venv          Use the current Python environment directly (CI)
  --seconds N        preview: seconds to render (default 60)
  -v, --verbose      Print commands before running them
  -h, --help         Show this text

Test selection: the local gate runs every test except those marked hardware or capture.
With --hosted it also skips render and slow. Hardware is never touched by this script.
USAGE
}

log() { printf '%s\n' "$*"; }
die() { printf 'error: %s\n' "$*" >&2; exit 1; }

run_cmd() {
    if [[ "$VERBOSE" -eq 1 ]]; then log "+ $*"; fi
    "$@"
}

python_cmd() {
    if [[ "$USE_VENV" -eq 1 ]]; then printf '%s\n' "$VENV_DIR/bin/python"; else printf '%s\n' "$PYTHON_BIN"; fi
}

# Install into the selected interpreter: pip when available, else uv (venvs created by uv have no pip).
pip_install() {
    local py; py="$(python_cmd)"
    if "$py" -m pip --version >/dev/null 2>&1; then
        run_cmd "$py" -m pip install --quiet "$@"
    elif command -v uv >/dev/null 2>&1; then
        run_cmd uv pip install --quiet --python "$py" "$@"
    else
        die "neither pip nor uv is available for $py"
    fi
}

ensure_deps() {
    command -v "$PYTHON_BIN" >/dev/null 2>&1 || die "python not found: $PYTHON_BIN (use --python)"
    if [[ "$USE_VENV" -eq 1 && ! -x "$VENV_DIR/bin/python" ]]; then
        run_cmd "$PYTHON_BIN" -m venv "$VENV_DIR"
    fi
    local py; py="$(python_cmd)"
    # Reinstall only when pyproject.toml is newer than the stamp.
    local stamp="$VENV_DIR/.sid-noel-installed"
    if [[ "$USE_VENV" -eq 0 || ! -f "$stamp" || "$ROOT_DIR/pyproject.toml" -nt "$stamp" ]]; then
        pip_install -e '.[dev]'
        if [[ "$USE_VENV" -eq 1 ]]; then touch "$stamp"; fi
    fi
}

ensure_render_deps() {
    ensure_deps
    local py; py="$(python_cmd)"
    "$py" -c 'import pyresidfp, scipy' 2>/dev/null || pip_install -e '.[render]'
}

require_node() {
    command -v node >/dev/null 2>&1 || die "node not found; install Node 20 or newer"
}

require_sidwave() {
    local dir="${SIDWAVE_DIR:-$ROOT_DIR/../sidwave/sidwave}"
    [[ -f "$dir/dist/sidwave.js" ]] || die "SIDWave build not found at $dir/dist (set SIDWAVE_DIR or build the sibling sidwave checkout)"
}

do_lint() {
    ensure_deps
    local py; py="$(python_cmd)"
    run_cmd "$py" -m ruff check .
    require_node
    local f
    for f in "$ROOT_DIR"/tools/*.mjs; do run_cmd node --check "$f"; done
    for f in "$ROOT_DIR"/tools/*.sh "$ROOT_DIR"/native/upic/build.sh "$ROOT_DIR/build.sh"; do
        [[ -f "$f" ]] && run_cmd bash -n "$f"
    done
    return 0
}

pytest_markers() {
    if [[ "$HOSTED" -eq 1 ]]; then printf '%s' 'not hardware and not capture and not render and not slow'
    else printf '%s' 'not hardware and not capture'; fi
}

do_test() {
    ensure_deps
    run_cmd "$(python_cmd)" -m pytest -m "$(pytest_markers)" ${ARGS[@]+"${ARGS[@]}"}
}

do_coverage() {
    ensure_deps
    run_cmd "$(python_cmd)" -m pytest -m "$(pytest_markers)" --cov-report=xml --cov-report=term-missing ${ARGS[@]+"${ARGS[@]}"}
}

do_render() {
    ensure_deps
    require_node
    require_sidwave
    local py; py="$(python_cmd)"
    mkdir -p "$ROOT_DIR/build"
    run_cmd "$py" music/cycle.py
    # keep the committed SIDWave scores (music/sidwave/, linked from README.md) in step with the Python score
    run_cmd "$py" music/cycle.py --export music/sidwave
    local delay=0
    [[ -f build/voice-delay.txt ]] && delay="$(cat build/voice-delay.txt)"
    TRACE_TIMEOUT_MS="${TRACE_TIMEOUT_MS:-15000}" run_cmd node tools/render_stream.mjs build/master.yaml \
        -o build/cycle.reu --window-bars 4 --pre-bars 2 --post-bars 2 --voice-delay "$delay" \
        --stats build/cycle-stats.json
    if [[ -f build/cycle.ua.json ]]; then
        # render_stream.mjs wrote the sampler records ($FD, version 2) and SIDWave's bank (cycle.ua.bin/.json)
        run_cmd "$py" tools/stream_checks.py build/cycle.reu --stats build/cycle-stats.json
    fi
    log "rendered build/cycle.reu"
}

do_preview() {
    ensure_render_deps
    [[ -f build/cycle.reu ]] || die "build/cycle.reu missing; run ./build.sh render first"
    run_cmd "$(python_cmd)" tools/preview.py build/cycle.reu -o build/cycle.wav --seconds "${PREVIEW_SECONDS:-60}"
}

do_package() {
    [[ -f build/upic/scene.reu && -f build/upic/scene.prg ]] || \
        die "build/upic/scene.reu and scene.prg missing; build them first (docs/HANDOVER.md, uPic scene image)"
    run_cmd bash tools/package_release.sh ${ARGS[@]+"${ARGS[@]}"}
}

do_ci() {
    log "== ci: lint =="
    do_lint
    log "== ci: tests =="
    do_test
    log "== ci: ok =="
}

do_clean() {
    run_cmd rm -rf -- "$ROOT_DIR/build" "$ROOT_DIR/dist" "$ROOT_DIR/coverage.xml" "$ROOT_DIR/.coverage" \
        "$ROOT_DIR/.pytest_cache" "$ROOT_DIR/.ruff_cache"
}

parse_args() {
    while [[ $# -gt 0 ]]; do
        case "$1" in
            ci|install|lint|test|coverage|render|preview|package|clean|help) COMMAND="$1"; shift ;;
            --hosted) HOSTED=1; shift ;;
            --python) [[ $# -ge 2 ]] || die "--python needs a value"; PYTHON_BIN="$2"; shift 2 ;;
            --venv) [[ $# -ge 2 ]] || die "--venv needs a value"; VENV_DIR="$2"; shift 2 ;;
            --no-venv) USE_VENV=0; shift ;;
            --seconds) [[ $# -ge 2 ]] || die "--seconds needs a value"; PREVIEW_SECONDS="$2"; shift 2 ;;
            -v|--verbose) VERBOSE=1; shift ;;
            -h|--help) COMMAND="help"; shift ;;
            --) shift; ARGS=("$@"); break ;;
            *) usage >&2; die "unknown argument: $1" ;;
        esac
    done
    [[ -n "$COMMAND" ]] || COMMAND="ci"
}

main() {
    cd "$ROOT_DIR"
    parse_args "$@"
    case "$COMMAND" in
        ci) ensure_deps; do_ci ;;
        install) ensure_deps ;;
        lint) do_lint ;;
        test) do_test ;;
        coverage) do_coverage ;;
        render) do_render ;;
        preview) do_preview ;;
        package) do_package ;;
        clean) do_clean ;;
        help) usage ;;
    esac
}

main "$@"
