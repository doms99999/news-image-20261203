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
    console.error(`Error: entry.png does not exist or cannot be accessed: ${err.message}`);
    process.exit(1);
  }

  if (!stats.isFile()) {
    console.error('Error: entry.png is not a regular file');
    process.exit(1);
  }

  if (stats.size < 1 || stats.size > 1048576) {
    console.error(`Error: entry.png size ${stats.size} is out of allowed range (1 to 1048576 bytes)`);
    process.exit(1);
  }

  let read1: Buffer;
  try {
    read1 = fs.readFileSync(srcPath);
  } catch (err: any) {
    console.error(`Error reading entry.png: ${err.message}`);
    process.exit(1);
  }

  if (read1.length < 24) {
    console.error('Error: entry.png is too small to contain valid PNG header and IHDR chunk');
    process.exit(1);
  }

  const pngSignature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  if (!read1.subarray(0, 8).equals(pngSignature)) {
    console.error('Error: Invalid PNG signature');
    process.exit(1);
  }

  const chunkType = read1.subarray(12, 16).toString('ascii');
  if (chunkType !== 'IHDR') {
    console.error(`Error: First chunk type is not IHDR (got ${chunkType})`);
    process.exit(1);
  }

  const width = read1.readUInt32BE(16);
  const height = read1.readUInt32BE(20);

  if (width !== 1024 || height !== 1024) {
    console.error(`Error: IHDR dimensions must be 1024x1024 (got ${width}x${height})`);
    process.exit(1);
  }

  const outputDir = process.env.MAKEFUN_OUTPUT_DIR || '/output';
  const destPath = path.join(outputDir, 'entry.png');

  try {
    fs.mkdirSync(outputDir, { recursive: true });
  } catch (err: any) {
    console.error(`Error creating output directory ${outputDir}: ${err.message}`);
    process.exit(1);
  }

  try {
    fs.copyFileSync(srcPath, destPath);
  } catch (err: any) {
    console.error(`Error copying entry.png to ${destPath}: ${err.message}`);
    process.exit(1);
  }

  let read2: Buffer;
  let read3: Buffer;
  try {
    read2 = fs.readFileSync(srcPath);
    read3 = fs.readFileSync(destPath);
  } catch (err: any) {
    console.error(`Error re-reading source or destination file: ${err.message}`);
    process.exit(1);
  }

  if (!read1.equals(read2) || !read1.equals(read3)) {
    console.error('Error: File verification failed (reads are not byte-identical)');
    process.exit(1);
  }

  console.log(`Copied ${destPath} (${stats.size} bytes)`);
  process.exit(0);
}

main();
