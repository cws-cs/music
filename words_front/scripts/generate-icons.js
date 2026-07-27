const fs = require('fs');
const path = require('path');

const iconsDir = path.join(__dirname, '../images/icons');
if (!fs.existsSync(iconsDir)) {
  fs.mkdirSync(iconsDir, { recursive: true });
}

function createPNG(width, height, r, g, b, a = 255) {
  const signature = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);
  
  function crc32(data) {
    let crc = 0xFFFFFFFF;
    const table = [];
    for (let i = 0; i < 256; i++) {
      let c = i;
      for (let j = 0; j < 8; j++) {
        c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
      }
      table[i] = c;
    }
    for (let i = 0; i < data.length; i++) {
      crc = table[(crc ^ data[i]) & 0xFF] ^ (crc >>> 8);
    }
    return (crc ^ 0xFFFFFFFF) >>> 0;
  }
  
  function createChunk(type, data) {
    const length = Buffer.alloc(4);
    length.writeUInt32BE(data.length);
    const typeBuffer = Buffer.from(type);
    const crcData = Buffer.concat([typeBuffer, data]);
    const crc = Buffer.alloc(4);
    crc.writeUInt32BE(crc32(crcData));
    return Buffer.concat([length, typeBuffer, data, crc]);
  }
  
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8;
  ihdr[9] = 6;
  ihdr[10] = 0;
  ihdr[11] = 0;
  ihdr[12] = 0;
  
  const rawData = [];
  for (let y = 0; y < height; y++) {
    rawData.push(0);
    for (let x = 0; x < width; x++) {
      rawData.push(r, g, b, a);
    }
  }
  
  const zlib = require('zlib');
  const compressed = zlib.deflateSync(Buffer.from(rawData));
  
  const ihdrChunk = createChunk('IHDR', ihdr);
  const idatChunk = createChunk('IDAT', compressed);
  const iendChunk = createChunk('IEND', Buffer.alloc(0));
  
  return Buffer.concat([signature, ihdrChunk, idatChunk, iendChunk]);
}

function createIcon(name, width, height, color) {
  const [r, g, b] = color;
  const png = createPNG(width, height, r, g, b);
  fs.writeFileSync(path.join(iconsDir, `${name}.png`), png);
  console.log(`Created ${name}.png`);
}

const grayColor = [153, 153, 153];
const orangeColor = [255, 102, 0];
const whiteColor = [255, 255, 255];
const redColor = [255, 50, 50];
const blueColor = [52, 152, 219];
const greenColor = [46, 204, 113];
const purpleColor = [155, 89, 182];

createIcon('home', 48, 48, grayColor);
createIcon('home-active', 48, 48, orangeColor);
createIcon('search', 48, 48, grayColor);
createIcon('search-active', 48, 48, orangeColor);
createIcon('playlist', 48, 48, grayColor);
createIcon('playlist-active', 48, 48, orangeColor);
createIcon('profile', 48, 48, grayColor);
createIcon('profile-active', 48, 48, orangeColor);
createIcon('play-default', 60, 60, orangeColor);
createIcon('back', 48, 48, grayColor);
createIcon('back-white', 48, 48, whiteColor);
createIcon('play', 48, 48, orangeColor);
createIcon('pause', 48, 48, orangeColor);
createIcon('prev', 48, 48, grayColor);
createIcon('next', 48, 48, grayColor);
createIcon('favorite', 48, 48, redColor);
createIcon('favorite-empty', 48, 48, grayColor);
createIcon('share', 48, 48, grayColor);
createIcon('more', 48, 48, grayColor);
createIcon('menu', 48, 48, grayColor);
createIcon('download', 48, 48, blueColor);
createIcon('setting', 48, 48, grayColor);
createIcon('history', 48, 48, purpleColor);
createIcon('list', 48, 48, grayColor);
createIcon('add', 48, 48, greenColor);
createIcon('delete', 48, 48, redColor);
createIcon('clear', 48, 48, grayColor);
createIcon('vip', 48, 48, [255, 215, 0]);

console.log('All icons created successfully!');