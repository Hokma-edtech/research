#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
build_dir=$(mktemp -d)
trap 'rm -rf -- "$build_dir"' EXIT
shopt -s nullglob
proofs=(lean/*.lean)
if (( ${#proofs[@]} == 0 )); then
    echo "No Lean proof modules found." >&2
    exit 1
fi

export LEAN_PATH="$build_dir"
lean --version
printf 'import Lean\n' > "$build_dir/Audit.lean"
for proof in "${proofs[@]}"; do
    module=${proof##*/}
    module=${module%.lean}
    lean -DwarningAsError=true --root=lean -o "$build_dir/$module.olean" "$proof"
    printf 'import %s\n' "$module" >> "$build_dir/Audit.lean"
done
cat ci/axioms.lean >> "$build_dir/Audit.lean"
lean -DwarningAsError=true --root="$build_dir" "$build_dir/Audit.lean"
