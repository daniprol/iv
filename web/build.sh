#!/bin/sh
# Builds the demo in target/web. Needs wasm-ld, the C library of WASI (`apt install wasi-libc`), and Binaryen's wasm-opt.
#
# Only Tree-sitter needs the C library. Blood has no settings for C that are only for WebAssembly, so two small programs add them.
set -eu
cd "$(dirname "$0")/.."
mkdir -p target/web/tools
cat > target/web/tools/cc <<'CC'
#!/bin/sh
case "$*" in *wasm32*) exec clang -isystem /usr/include/wasm32-wasi -D__wasi__ "$@" ;; *) exec clang "$@" ;; esac
CC
cat > target/web/tools/ld <<'LD'
#!/bin/sh
exec wasm-ld "$@" /usr/lib/wasm32-wasi/libc.a
LD
chmod +x target/web/tools/*
BLOOD_CC=$PWD/target/web/tools/cc BLOOD_WASM_LD=$PWD/target/web/tools/ld \
    blood build web.main --release --target wasm32-unknown-unknown -o target/web/iv.wasm
cp web/page/* target/web/
"${WASM_OPT:-wasm-opt}" --enable-simd --enable-bulk-memory --enable-bulk-memory-opt --enable-mutable-globals --enable-sign-ext \
    --enable-nontrapping-float-to-int --enable-multivalue --enable-reference-types target/web/iv.wasm -o target/web/iv-old.wasm \
    --asyncify --pass-arg=asyncify-imports@env.iv_page_wait --pass-arg=asyncify-ignore-indirect
