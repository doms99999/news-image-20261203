import * as fs from 'node:fs';
import * as path from 'node:path';
import { fileURLToPath } from 'node:url';

function main() {
  const __filename = fileURLToPath(import.meta.url);
  const __dirname = path.dirname(__filename);

  const srcPath = path.join(__dirname, 'entry.png');

  let stats: fs.Stats;
  try {
    stats = fs.statSync(srcPath);
  } catch (err: any) {
    console.error(`Error: File existence check failed for entry.png: ${err.message}`);
    process.exit(1);
  }

  if (!stats.isFile()) {
    console.error('Error: Regular file check failed: entry.png is not a regular file');
    process.exit(1);
  }

  if (stats.size < 1 || stats.size > 1048576) {
    console.error(`Error: File size range check failed: entry.png size ${stats.size} is out of allowed range (1 to 1048576 bytes)`);
    process.exit(1);
  }

  let read1: Buffer;
  try {
    read1 = fs.readFileSync(srcPath);
  } catch (err: any) {
    console.error(`Error: File read check failed for entry.png: ${err.message}`);
    process.exit(1);
  }

  if (read1.length < 33) {
    console.error('Error: Buffer size check failed: entry.png is too small to contain a valid PNG IHDR chunk');
    process.exit(1);
  }

  const pngSignature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  if (!read1.subarray(0, 8).equals(pngSignature)) {
    console.error('Error: PNG signature check failed: Invalid PNG signature');
    process.exit(1);
  }

  const chunkLength = read1.readUInt32BE(8);
  if (chunkLength !== 13) {
    console.error(`Error: IHDR chunk length check failed: IHDR length must be 13 (got ${chunkLength})`);
    process.exit(1);
  }

  const chunkType = read1.subarray(12, 16).toString('ascii');
  if (chunkType !== 'IHDR') {
    console.error(`Error: First chunk type check failed: First chunk type is not IHDR (got ${chunkType})`);
    process.exit(1);
  }

  const width = read1.readUInt32BE(16);
  const height = read1.readUInt32BE(20);

  if (width !== 1024 || height !== 1024) {
    console.error(`Error: IHDR dimensions check failed: IHDR dimensions must be 1024x1024 (got ${width}x${height})`);
    process.exit(1);
  }

  const bitDepth = read1[24];
  const validBitDepths = [1, 2, 4, 8, 16];
  if (!validBitDepths.includes(bitDepth)) {
    console.error(`Error: IHDR bit depth check failed: bit depth must be one of 1, 2, 4, 8, 16 (got ${bitDepth})`);
    process.exit(1);
  }

  const colorType = read1[25];
  const validColorTypes = [0, 2, 3, 4, 6];
  if (!validColorTypes.includes(colorType)) {
    console.error(`Error: IHDR color type check failed: color type must be one of 0, 2, 3, 4, 6 (got ${colorType})`);
    process.exit(1);
  }

  const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
  const destPath = path.join(outputDir, 'entry.png');

  try {
    fs.mkdirSync(outputDir, { recursive: true });
  } catch (err: any) {
    console.error(`Error: Output directory creation check failed for ${outputDir}: ${err.message}`);
    process.exit(1);
  }

  try {
    fs.copyFileSync(srcPath, destPath);
  } catch (err: any) {
    console.error(`Error: File copy check failed when copying entry.png to ${destPath}: ${err.message}`);
    process.exit(1);
  }

  let read2: Buffer;
  let read3: Buffer;
  try {
    read2 = fs.readFileSync(srcPath);
    read3 = fs.readFileSync(destPath);
  } catch (err: any) {
    console.error(`Error: File re-read check failed: ${err.message}`);
    process.exit(1);
  }

  if (!read1.equals(read2) || !read1.equals(read3)) {
    console.error('Error: Byte-identical verification check failed: source and destination files are not byte-identical');
    process.exit(1);
  }

  console.log(`Copied ${destPath} (${stats.size} bytes)`);
  process.exit(0);
}

main();
