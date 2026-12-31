#!/bin/zsh
cd "${0:A:h}"
if curl -fsS http://127.0.0.1:8919/data >/dev/null 2>&1; then open http://127.0.0.1:8919; exit; fi
[[ -x .engine/target/release/s19sim && -f .engine/viewer/portraits/0.png ]] || python3 setup.py || exit 1
exec python3 lab.py
