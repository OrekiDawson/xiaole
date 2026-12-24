const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { PNG } = require("pngjs");
const { initializeCanvas, readPsd } = require("ag-psd");

initializeCanvas(undefined, undefined, (width, height) => ({
  width, height, data: new Uint8ClampedArray(width * height * 4),
}));
const directory = process.argv[2];
const manifest = JSON.parse(fs.readFileSync(path.join(directory, "layers.json")));
const composite = PNG.sync.read(fs.readFileSync(path.join(directory, "deepy-boy.png")));
const decoded = readPsd(fs.readFileSync(path.join(directory, "deepy-boy.psd")), {
  useImageData: true, skipThumbnail: true,
});
function sameVisiblePixels(a, b, channelTolerance) {
  assert.equal(a.length, b.length);
  for (let i = 0; i < a.length; i += 4) {
    if (a[i + 3] !== b[i + 3]) return false;
    if (a[i + 3] === 0) continue;
    for (let j = 0; j < 3; j++) {
      if (Math.abs(a[i + j] - b[i + j]) * a[i + 3] / 255 > channelTolerance) return false;
    }
  }
  return true;
}
assert.equal(decoded.colorMode, 3);
assert.equal(decoded.bitsPerChannel, 8);
assert.equal(decoded.width, composite.width);
assert.equal(decoded.height, composite.height);
assert.equal(decoded.children.length, 50);
assert.ok(sameVisiblePixels(decoded.imageData.data, composite.data, 2), "merged preview differs");
const seen = [];
for (const [i, read] of decoded.children.entries()) {
  const entry = manifest.layers[i];
  assert.equal(read.name, entry.name);
  assert.equal(read.hidden, !entry.visibleByDefault, read.name);
  assert.deepEqual([read.left, read.top, read.right, read.bottom], entry.bounds, read.name);
  const png = PNG.sync.read(fs.readFileSync(path.join(directory, entry.file)));
  assert.equal(png.width, 1600);
  assert.equal(png.height, 2200);
  const cropped = new PNG({ width: read.right - read.left, height: read.bottom - read.top });
  PNG.bitblt(png, cropped, read.left, read.top, cropped.width, cropped.height, 0, 0);
  assert.ok(sameVisiblePixels(read.imageData.data, cropped.data, 0), read.name);
  seen.push(read.name);
}
console.log("PASS: RGB8 PSD read-back; 50 layer names, stack positions, bounds, visibility and visible RGBA pixels match PNG; merged preview matches within two premultiplied RGB levels.");
