#!/usr/bin/env bash
set -euo pipefail

fail() { echo "FAIL: $*" >&2; exit 1; }

command -v git-lfs >/dev/null 2>&1 || fail "git-lfs не установлен (Ubuntu: sudo apt install git-lfs)"
git lfs env >/dev/null 2>&1 || fail "git-lfs не инициализирован (выполните: git lfs install)"

git config --get filter.lfs.process >/dev/null || fail "LFS-фильтры не настроены (выполните: git lfs install --local)"

if ! git lfs fsck >/dev/null 2>&1; then
  echo "FAIL: отсутствуют LFS-объекты, выполните: git lfs pull" >&2
  exit 1
fi

pointers=$( { git grep -Il 'version https://git-lfs.github.com/spec/v1' -- . 2>/dev/null || true; } | wc -l)
if [ "$pointers" -gt 0 ]; then
  fail "в рабочем дереве $pointers LFS-указателей вместо файлов, выполните: git lfs pull"
fi

echo "OK: git-lfs $(git lfs version | awk '{print $1}' | cut -d/ -f2), объекты на месте"
