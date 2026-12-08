#!/usr/bin/env bash
set -euo pipefail

# Install istack skills into one or more agent harnesses via symlinks (default) or copy.
#
# Usage:
#   ./scripts/install.sh --target hermes|codex|claude|cursor|agents|all [--copy] [--project <dir>] [--router-only]
#
# Modes:
#   default        Symlink every skill directory in skills/ into the target skill directory.
#   --router-only  Symlink only the single `istack` router skill (keeps startup index tiny)
#                  plus a link to the full repo at <harness-home>/istack.
#   --copy         Copy files instead of symlinking.
#   --project DIR  Install into project-local skills dir inside DIR instead of user home.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SKILLS_SRC="${REPO_ROOT}/skills"

TARGET=""
COPY_MODE=0
ROUTER_ONLY=0
PROJECT_DIR=""

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh --target <target> [options]

Targets:
  hermes   Install into $HERMES_HOME/skills/istack/ (or <project>/.hermes/skills/)
  codex    Install into ~/.agents/skills/ (or <project>/.agents/skills/)
  claude   Install into ~/.claude/skills/ (or <project>/.claude/skills/)
  cursor   Install into ~/.cursor/skills/ (or <project>/.cursor/skills/)
  agents   Install into ~/.agents/skills/ (or <project>/.agents/skills/) — universal Agent Skills path
  all      Install into hermes, agents (Codex/OpenCode/universal), and claude

Options:
  --copy         Copy skill directories instead of symlinking
  --router-only  Install only the `istack` router skill (minimal startup prompt footprint)
  --project DIR  Install into a project directory instead of user home
  -h, --help     Show this help
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target|-t)
      TARGET="${2:-}"
      shift 2
      ;;
    --copy)
      COPY_MODE=1
      shift
      ;;
    --router-only)
      ROUTER_ONLY=1
      shift
      ;;
    --project)
      PROJECT_DIR="${2:-}"
      shift 2
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

if [[ -z "${TARGET}" ]]; then
  echo "Error: --target is required." >&2
  usage >&2
  exit 2
fi

install_one_skill() {
  local src_dir="$1"
  local dst_dir="$2"
  local name
  name="$(basename "${src_dir}")"
  local dest="${dst_dir}/${name}"

  mkdir -p "${dst_dir}"
  if [[ -L "${dest}" ]]; then
    rm -f "${dest}"
  elif [[ -e "${dest}" ]]; then
    if [[ "${COPY_MODE}" -eq 1 ]]; then
      rm -rf "${dest}"
    else
      echo "Skipping ${dest}: non-symlink path already exists (remove it or pass --copy)." >&2
      return 0
    fi
  fi

  if [[ "${COPY_MODE}" -eq 1 ]]; then
    cp -R "${src_dir}" "${dest}"
  else
    ln -s "${src_dir}" "${dest}"
  fi
}

install_target() {
  local t="$1"
  local dest_root=""
  local hermes_home="${HERMES_HOME:-${HOME}/.hermes}"

  case "${t}" in
    hermes)
      if [[ -n "${PROJECT_DIR}" ]]; then
        dest_root="${PROJECT_DIR}/.hermes/skills"
      else
        dest_root="${hermes_home}/skills/istack"
      fi
      ;;
    codex|agents)
      if [[ -n "${PROJECT_DIR}" ]]; then
        dest_root="${PROJECT_DIR}/.agents/skills"
      else
        dest_root="${HOME}/.agents/skills"
      fi
      ;;
    claude)
      if [[ -n "${PROJECT_DIR}" ]]; then
        dest_root="${PROJECT_DIR}/.claude/skills"
      else
        dest_root="${HOME}/.claude/skills"
      fi
      ;;
    cursor)
      if [[ -n "${PROJECT_DIR}" ]]; then
        dest_root="${PROJECT_DIR}/.cursor/skills"
      else
        dest_root="${HOME}/.cursor/skills"
      fi
      ;;
    *)
      echo "Error: unsupported target '${t}'." >&2
      exit 2
      ;;
  esac

  mkdir -p "${dest_root}"
  if [[ "${ROUTER_ONLY}" -eq 1 ]]; then
    install_one_skill "${SKILLS_SRC}/istack" "${dest_root}"
    echo "Installed istack router skill -> ${dest_root}/istack"
  else
    local count=0
    for sdir in "${SKILLS_SRC}"/*/; do
      [[ -f "${sdir}SKILL.md" ]] || continue
      install_one_skill "${sdir%/}" "${dest_root}"
      count=$((count + 1))
    done
    echo "Installed ${count} skills -> ${dest_root}"
  fi
}

if [[ "${TARGET}" == "all" ]]; then
  for t in hermes agents claude; do
    install_target "${t}"
  done
else
  install_target "${TARGET}"
fi
