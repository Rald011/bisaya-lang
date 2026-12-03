#!/bin/sh
# Copies the interpreter into docs/ so the web playground can load it
mkdir -p docs/bisaya
for f in __init__ lexer parser interpreter; do
  cp bisaya/$f.py docs/bisaya/$f.py
done
echo "docs synced"
