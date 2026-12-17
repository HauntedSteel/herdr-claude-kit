# newproject: start a new project with the starter kit and a lead Claude.
# Usage (in a Herdr terminal):   newproject <name>      e.g.  newproject trip planner
# pm: start the projects manager (Claude in the kit folder, named projects-manager).
# Loaded from your shell's startup file (~/.zshrc, or ~/.bashrc and ~/.bash_profile for bash)
# with one line that install.sh adds:
#   source "<kit folder>/newproject.zsh"
# Works in zsh and bash. Projects are made next to the kit folder, in the folder that holds it
# (the projects manager looks for them there).

if [ -n "${ZSH_VERSION:-}" ]; then
  _NEWPROJECT_KIT="${${(%):-%x}:A:h}"
else
  _NEWPROJECT_KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
fi

newproject() {
  local kit="$_NEWPROJECT_KIT"
  local root="$(dirname "$kit")"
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
  if [ ! -d "$kit/starter-kit" ]; then
    echo "Can't find the starter kit at $kit/starter-kit."; return 1
  fi
  mkdir -p "$dir" && cp -R "$kit/starter-kit/." "$dir/" && cd "$dir" && git init -q || return 1
  echo "Made $dir with the starter kit. Starting the lead…"
  claude --add-dir "$kit" -- "You're the lead of a new project called \"$name\". Read \"$kit/GUIDE.md\" (Parts 2 and 3), then \"$kit/local/guide-additions.md\" if it exists (the user's own preferences and tools; it wins where it differs). The starter kit is already copied into this folder and git is set up (git init). Do the setup checks from Part 2b steps 1 and 3, then ask me what the idea is and start the planning conversation."
}

# pm: start the projects manager from any folder. Goes to the kit folder and starts Claude with
# the fixed name the leads look for. Anything after pm is passed to claude (e.g. pm --continue).
pm() {
  cd "$_NEWPROJECT_KIT" || return 1
  claude -n projects-manager "$@"
}
