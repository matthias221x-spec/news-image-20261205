// Front-page entry: "Sum up 5 December's world news in one image"
// (make.fun competition news-image-20261205, $100 / top 50).
//
// The picture is entry.png beside this file: a 1024x1024 newspaper front
// page drawn by draw.py from five stories verified for Saturday 5 December
// 2026 (Fort Hood firing squad at 1 PM CT; World Chess Championship Game 9,
// Sindarov 5-3 Gukesh; Bitcoin near $48,500; US flu surging, 30 states high;
// Eisenkot near a government in Israel). This program delivers that picture
// to the output directory, deterministically: it first proves the file is a
// whole, in-limits PNG (signature, IHDR, every chunk's CRC, an IEND, and
// IDAT data that inflates to exactly the scanlines the header describes),
// then copies it and verifies the copy byte-for-byte.
//
// Node 22, standard library only, no network. Outside the grader's
// container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { inflateSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

// ---- the picture this program delivers ------------------------------------

const DAY = 'Saturday, 5 December 2026';
const STORIES: Array<{ beat: string; headline: string }> = [
  { beat: 'UNITED STATES', headline: 'FIRING SQUAD TODAY — Fort Hood, 1 PM CT' },
  { beat: 'SPORT', headline: 'GAME 9 TODAY — Sindarov 5–3 Gukesh, Geneva' },
  { beat: 'MARKETS', headline: 'BITCOIN $48,500 — the slide goes on' },
  { beat: 'HEALTH', headline: 'FLU SURGING — 30 states high or very high' },
  { beat: 'ISRAEL', headline: 'EISENKOT NEARS A GOVERNMENT' },
];

const GATE = { maxBytes: 1048576, maxWidth: 1024, maxHeight: 1024 };
const EXPECTED = {
  width: 1024,
  height: 1024,
  // sha256 of entry.png as drawn by draw.py (BUILD_LOG §3).
  sha256: 'a3899267201a8896a9e88583ad5b55456649d17083863383c0f59c5cc3639e9c',
};

// ---- CRC-32 (IEEE, the one PNG uses) ---------------------------------------

const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) !== 0 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(bytes: Uint8Array, start: number, end: number): number {
  let c = 0xffffffff;
  for (let i = start; i < end; i++) c = CRC_TABLE[(c ^ bytes[i]!) & 0xff]! ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}

// ---- PNG reading -----------------------------------------------------------

const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

interface PngFacts {
  width: number;
  height: number;
  bitDepth: number;
  colorType: number;
  interlace: number;
  idat: Uint8Array[];
  chunkCount: number;
}

function u32be(b: Uint8Array, at: number): number {
  return ((b[at]! << 24) | (b[at + 1]! << 16) | (b[at + 2]! << 8) | b[at + 3]!) >>> 0;
}

function ascii(b: Uint8Array, at: number, len: number): string {
  return String.fromCharCode(...b.subarray(at, at + len));
}

/** Parse a PNG's chunks, verifying each chunk's CRC; throws on any defect. */
function parsePng(bytes: Uint8Array): PngFacts {
  if (bytes.length < 8 || !PNG_SIGNATURE.every((v, i) => bytes[i] === v)) {
    throw new Error('not a PNG (bad signature)');
  }
  let at = 8;
  let ihdr: PngFacts | null = null;
  const idat: Uint8Array[] = [];
  let chunkCount = 0;
  let sawIend = false;
  while (at + 8 <= bytes.length) {
    const length = u32be(bytes, at);
    const type = ascii(bytes, at + 4, 4);
    const dataStart = at + 8;
    const dataEnd = dataStart + length;
    if (dataEnd + 4 > bytes.length) throw new Error(`chunk ${type} overruns the file`);
    const storedCrc = u32be(bytes, dataEnd);
    const actualCrc = crc32(bytes, at + 4, dataEnd);
    if (storedCrc !== actualCrc) throw new Error(`chunk ${type} fails its CRC`);
    chunkCount++;
    if (type === 'IHDR') {
      if (chunkCount !== 1 || length !== 13) throw new Error('IHDR must be the first chunk, 13 bytes');
      ihdr = {
        width: u32be(bytes, dataStart),
        height: u32be(bytes, dataStart + 4),
        bitDepth: bytes[dataStart + 8]!,
        colorType: bytes[dataStart + 9]!,
        interlace: bytes[dataStart + 12]!,
        idat,
        chunkCount: 0,
      };
    } else if (type === 'IDAT') {
      if (ihdr === null) throw new Error('IDAT before IHDR');
      idat.push(bytes.subarray(dataStart, dataEnd));
    } else if (type === 'IEND') {
      if (length !== 0) throw new Error('IEND carries data');
      sawIend = true;
      if (dataEnd + 4 !== bytes.length) throw new Error('bytes after IEND');
      break;
    }
    at = dataEnd + 4;
  }
  if (ihdr === null) throw new Error('no IHDR chunk');
  if (!sawIend) throw new Error('no IEND chunk');
  if (idat.length === 0) throw new Error('no IDAT chunk');
  ihdr.chunkCount = chunkCount;
  return ihdr;
}

const CHANNELS: Record<number, number> = { 0: 1, 2: 3, 3: 1, 4: 2, 6: 4 };

/** Check the IDAT data inflates to exactly the scanlines the header describes. */
function checkImageData(png: PngFacts): void {
  if (png.interlace !== 0) throw new Error('interlaced PNGs are not supported');
  if (png.bitDepth !== 8) throw new Error(`bit depth ${png.bitDepth} is not supported`);
  const channels = CHANNELS[png.colorType];
  if (channels === undefined) throw new Error(`colour type ${png.colorType} is not supported`);
  const total = png.idat.reduce((n, c) => n + c.length, 0);
  const joined = new Uint8Array(total);
  let off = 0;
  for (const c of png.idat) {
    joined.set(c, off);
    off += c.length;
  }
  const raw = inflateSync(joined);
  const expected = png.height * (1 + png.width * channels);
  if (raw.length !== expected) {
    throw new Error(`IDAT inflates to ${raw.length} bytes, header describes ${expected}`);
  }
}

function sha256Hex(bytes: Uint8Array): string {
  return createHash('sha256').update(bytes).digest('hex');
}

// ---- deliver the picture ---------------------------------------------------

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const source = join(here, 'entry.png');
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
  const target = join(outDir, 'entry.png');

  const bytes = readFileSync(source);
  const problems: string[] = [];
  if (bytes.length > GATE.maxBytes) {
    problems.push(`is ${bytes.length.toLocaleString('en-US')} bytes (max ${GATE.maxBytes.toLocaleString('en-US')})`);
  }
  let png: PngFacts | null = null;
  try {
    png = parsePng(bytes);
    checkImageData(png);
  } catch (err) {
    problems.push(err instanceof Error ? err.message : String(err));
  }
  if (png !== null) {
    if (png.width !== EXPECTED.width || png.height !== EXPECTED.height) {
      problems.push(`is ${png.width}x${png.height} pixels (expected ${EXPECTED.width}x${EXPECTED.height})`);
    }
    if (png.width > GATE.maxWidth || png.height > GATE.maxHeight) {
      problems.push(`is ${png.width}x${png.height} pixels (max ${GATE.maxWidth}x${GATE.maxHeight})`);
    }
  }
  const digest = sha256Hex(bytes);
  if (digest !== EXPECTED.sha256) problems.push('does not match the picture draw.py wrote (sha256 mismatch)');
  if (problems.length > 0) {
    console.error(`main.ts: refusing entry.png (${DAY}):`);
    for (const p of problems) console.error(`  - ${p}`);
    process.exitCode = 1;
    return;
  }

  mkdirSync(outDir, { recursive: true });
  copyFileSync(source, target);
  const copied = readFileSync(target);
  if (copied.length !== bytes.length || sha256Hex(copied) !== digest) {
    console.error('main.ts: the copy does not match the source byte-for-byte');
    process.exitCode = 1;
    return;
  }
  console.log(
    `main.ts: wrote ${target} (${bytes.length.toLocaleString('en-US')} bytes, ` +
      `${png!.width}x${png!.height}, ${png!.chunkCount} PNG chunks, sha256 ${digest.slice(0, 12)}…)`,
  );
  console.log(`  ${DAY}: ${STORIES.map((s) => s.headline).join(' | ')}`);
}

main();
