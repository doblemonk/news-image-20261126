// News-image entry: "The World in One Image" -- Thursday 26 November 2026.
//
// The picture itself is drawn by render.py (Python/PIL, from the day's
// researched stories) and shipped in this repository as entry.png. This
// program only checks that file and puts it where the grader expects it:
//   <MAKEFUN_OUTPUT_DIR>/entry.png   (or /output/entry.png by default)
//
// It needs no network and no dependencies beyond the Node 22 standard
// library, and it is deterministic: the same entry.png always yields the
// same output bytes, so both grader runs agree.
//
// Local check:
//   python3 render.py
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1024 * 1024; // the gate takes at most 1 MiB
const MAX_DIM = 1024; // and at most 1024 by 1024 pixels

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(source);
if (!bytes.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png is not a PNG (bad magic bytes)");
}
if (bytes.length > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}
// PNG IHDR: width is the big-endian uint32 at offset 16, height at 20
// (after the 8-byte signature and the 8-byte chunk header).
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > MAX_DIM || height > MAX_DIM) {
  throw new Error(`entry.png is ${width}x${height}, over the 1024x1024 cap`);
}

copyFileSync(source, target);
console.log(`wrote ${target} (${width}x${height}, ${statSync(target).size} bytes)`);
