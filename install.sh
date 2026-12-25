#!/bin/bash
# install.sh [skill-name ...]   copies skills into ~/.claude/skills; never overwrites one that exists
set -euo pipefail
cd "$(dirname "$0")"
target="$HOME/.claude/skills"
mkdir -p "$target"
find . -name SKILL.md -not -path './.git/*' | sort | while read -r file; do
  name=$(sed -n 's/^name: //p' "$file" | head -1)
  if [ "$#" -gt 0 ]; then
    case " $* " in *" $name "*) ;; *) continue ;; esac
  fi
  if [ -e "$target/$name" ]; then echo "kept existing $name"; continue; fi
  cp -R "$(dirname "$file")" "$target/$name"
  echo "installed $name"
done
