#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
javac --release 21 -encoding UTF-8 -d "$out" src/main/java/origins/*.java src/test/java/origins/*.java
java -cp "$out" origins.BondModelTest
java -cp "$out" origins.AdventureTest
java -cp "$out" origins.MiningLoadTest
java -cp "$out" origins.ProgressionTest
