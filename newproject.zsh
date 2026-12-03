# newproject: start a new project with the starter kit and a lead Claude.
# Usage (in a Herdr terminal):   newproject <name>      e.g.  newproject trip planner
# Loaded from your shell's startup file (~/.zshrc or ~/.bashrc) with one line that install.sh adds:
#   source "<kit folder>/newproject.zsh"
# Works in zsh and bash. Projects are made next to the kit folder, in the folder that holds it.
# To put them somewhere else, set NEWPROJECT_ROOT before the source line.

if [ -n "${ZSH_VERSION:-}" ]; then
  _NEWPROJECT_KIT="${${(%):-%x}:A:h}"
else
  _NEWPROJECT_KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
fi

newproject() {
  local guides="$_NEWPROJECT_KIT"
  local root="${NEWPROJECT_ROOT:-$(dirname "$guides")}"
  local name="$*"                       # all the words, so spaces need no quotes
  if [ -z "$name" ]; then
    echo "Usage: newproject <name>   (e.g. newproject trip planner)"; return 1
  fi
  case "$name" in
    */*|.*) echo "Please use a plain name: no / and not starting with a dot."; return 1 ;;
  esac
  local dir="$root/$name"
  if [ -e "$dir" ]; then
    echo "There's already a project called '$name' in $root. Pick another name."; return 1
  fi
  if [ ! -d "$guides/starter-kit" ]; then
    echo "Can't find the starter kit at $guides/starter-kit."; return 1
  fi
  mkdir -p "$dir" && cp -R "$guides/starter-kit/." "$dir/" && cd "$dir" && git init -q || return 1
  echo "Made $dir with the starter kit. Starting the lead…"
  claude --add-dir "$guides" -- "You're the lead of a new project called \"$name\". Read \"$guides/GUIDE.md\" (Parts 2 and 3), then \"$guides/local/guide-additions.md\" if it exists (the user's own preferences and tools; it wins where it differs). The starter kit is already copied into this folder and git is set up (git init). Do the setup checks from Part 2b steps 1 and 3, then ask me what the idea is and start the planning conversation."
}
