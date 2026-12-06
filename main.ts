// Entry for make.fun's "Sum up 6 December's world news in one image".
//
// The image is entry.png beside this file: a one-page newspaper of Sunday
// 6 December 2026, drawn by draw.py at design time. This program's job is the
// run contract: copy the bytes to the output folder, and fail loudly if the
// picture is not one the gate would accept (whole PNG, at most 1 MiB, at most
// 1024x1024), so a broken file never reaches submission unnoticed.
//
// Runs with no network and writes the same bytes every time.
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const picture = readFileSync(new URL('./entry.png', import.meta.url));

if (picture.length > MAX_BYTES) throw new Error(`entry.png is ${picture.length} bytes (max ${MAX_BYTES})`);
if (!picture.subarray(0, 8).equals(PNG_SIGNATURE)) throw new Error('entry.png is not a PNG');
if (picture.toString('ascii', 12, 16) !== 'IHDR') throw new Error('entry.png has no IHDR chunk');

const width = picture.readUInt32BE(16);
const height = picture.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) throw new Error(`entry.png is ${width}x${height} (max ${MAX_SIDE})`);

copyFileSync(new URL('./entry.png', import.meta.url), join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png'));
console.error(`wrote entry.png (${width}x${height}, ${picture.length} bytes)`);
