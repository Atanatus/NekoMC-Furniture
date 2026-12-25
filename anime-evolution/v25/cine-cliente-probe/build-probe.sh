#!/usr/bin/env bash
# Compile with already-downloaded and verified official dependencies; no downloads.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
TC="${1:?usage build-probe.sh /path/to/verified/toolchain}"
TC="$(cd "$TC" && pwd)"
JAVA="$TC/jdk-25.0.5.1+2/bin/java"
JAVAC="$TC/jdk-25.0.5.1+2/bin/javac"
JAR="$TC/jdk-25.0.5.1+2/bin/jar"
cd "$TC"
echo '4c2bf9e253762186ec9d85a4583ace96caa2a82e  client.jar' | sha1sum -c
cat <<'CHECKS' | sha256sum -c
789eaeb483dc47eb26946550e3df675c44051d92f7c5d1658a585e9c5fcc29a7  fabric-api.jar
d0c5a082e07410aaff9de7ab196aa6b4236002870f9ba3ad5c1260fcce5110ad  fabric-loader.jar
c95083e2dd36272d98db4b08ba7b4963bcab02f06c52e7c921fab17728834aeb  jcef-api.jar
CHECKS
CP="$TC/client.jar:$TC/fabric-loader.jar:$TC/jcef-api.jar:$(find "$TC/api/META-INF/jars" "$TC/libs" -name '*.jar' | paste -sd:)"
OUT="$(mktemp -d)"
trap 'rm -rf -- "$OUT"' EXIT
mkdir "$OUT/probe" "$OUT/tests" "$OUT/adapter"
"$JAVAC" -cp "$CP" -d "$OUT/probe" $(find "$ROOT/src/main/java" -name '*.java' ! -name CefFrameBridge.java)
"$JAVAC" -cp "$CP:$OUT/probe" -d "$OUT/adapter" "$ROOT/src/main/java/nekomc/cinema/CefFrameBridge.java"
"$JAVAC" -cp "$CP:$OUT/probe" -d "$OUT/tests" "$ROOT/tests/"*.java
for t in FrameMailboxTest SnapshotTest PayloadWireTest ScreenGeometryTest; do
 "$JAVA" -cp "$CP:$OUT/probe:$OUT/tests" "$t"
done
cp "$ROOT/src/main/resources/fabric.mod.json" "$OUT/probe"
# Only our compiled client probe classes; no Mojang/Fabric/CEF bytes or test/support binaries.
mkdir -p "$ROOT/out"
"$JAR" --create --file "$ROOT/out/NekoMC-Cinema-Probe-0.1.0.jar" -C "$OUT/probe" .
"$JAR" --create --file "$ROOT/out/NekoMC-Cef-Frame-Adapter-compile-only.jar" -C "$OUT/adapter" .
"$JAR" tf "$ROOT/out/NekoMC-Cinema-Probe-0.1.0.jar"
