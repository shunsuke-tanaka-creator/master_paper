#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname -- "${BASH_SOURCE[0]}")/.."

mkdir -p build
work_dir=$(mktemp -d build/.latex.XXXXXXXX)
trap 'rm -rf -- "$work_dir"' EXIT

# リポジトリ直下の旧 .aux や .bbl を読み込まないよう、原稿と図だけを別の場所で組版する。
cp thesis.tex references.bib "$work_dir/"
cp -R chapters figures "$work_dir/"
(
  cd "$work_dir"
  latexmk -norc -lualatex -interaction=nonstopmode -halt-on-error -file-line-error thesis.tex
)
mv -f -- "$work_dir/thesis.pdf" build/thesis.pdf
printf '%s\n' 'OK: build/thesis.pdf'
