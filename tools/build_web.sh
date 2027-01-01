#!/bin/sh
# Builds iv for web pages, in target/web: everything that "Try iv here" on the website needs. web/README.md explains it.
#
# It needs clang, wasm-ld, the C library of WASI and Node. On Ubuntu: apt install clang lld wasi-libc
set -eu
cd "$(dirname "$0")/.."
wasi=${WASI:-/usr}
[ -f "$wasi/lib/wasm32-wasi/libc.a" ] || { echo "There is no C library for WebAssembly in $wasi. Install wasi-libc, or set WASI." >&2; exit 1; }
out=target/web
mkdir -p "$out/tools"

# Only Tree-sitter needs the C library. A package.blood can have settings for C on macOS, Linux and Windows, but not for WebAssembly. So these
# two stand between Blood and the real programs, and add them. What is still missing after that are the functions of the page.
cat > "$out/tools/clang" <<END
#!/bin/sh
case "\$*" in
    *wasm32*) exec clang -isystem "$wasi/include/wasm32-wasi" -D__wasi__ "\$@" ;;
    *) exec clang "\$@" ;;
esac
END
cat > "$out/tools/wasm-ld" <<END
#!/bin/sh
exec wasm-ld --allow-undefined "\$@" "$wasi/lib/wasm32-wasi/libc.a"
END
chmod +x "$out/tools/clang" "$out/tools/wasm-ld"
BLOOD_CC="$PWD/$out/tools/clang" BLOOD_WASM_LD="$PWD/$out/tools/wasm-ld" \
    blood build web.main --release --target wasm32-unknown-unknown -o "$out/whole.wasm"

# Lets iv wait in the middle of its main loop, see web/main.blood. Nothing calls `wait` through a stored function, so Asyncify only has to
# change the few functions that call it by name. Version 108, which Ubuntu has, makes the module twice as large.
npx --yes --package=binaryen@134.0.0 wasm-opt "$out/whole.wasm" -o "$out/iv.wasm" --enable-simd --enable-bulk-memory --enable-mutable-globals --enable-sign-ext \
    --enable-nontrapping-float-to-int --enable-multivalue --enable-reference-types \
    --asyncify --pass-arg=asyncify-imports@env.iv_page_wait --pass-arg=asyncify-ignore-indirect

# Packed here, because we can't choose what the web server packs. The page unpacks it.
gzip -9 -c "$out/iv.wasm" > "$out/iv.wasm.gz"
cp web/page/* "$out/"
rm -r "$out/tools" "$out/whole.wasm" "$out/iv.wasm"
ls -l "$out/iv.wasm.gz"
