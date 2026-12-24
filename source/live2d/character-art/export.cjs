const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { Resvg } = require("@resvg/resvg-js");
const { PNG } = require("pngjs");
const { initializeCanvas, writePsdBuffer } = require("ag-psd");

const directory = process.argv[2];
const source = fs.readFileSync(path.join(directory, "deepy-boy.svg"), "utf8");
const prefix = source.slice(0, source.indexOf("</defs>"));
const layers = [...source.matchAll(/^  <g id="([^"]+)"( display="none")?>[\s\S]*?<\/g>/gm)];
assert.equal(layers.length, 50);
assert.equal(new Set(layers.map(layer => layer[1])).size, layers.length);

const pngDirectory = path.join(directory, "layers");
fs.mkdirSync(pngDirectory, { recursive: true });
initializeCanvas(undefined, undefined, (width, height) => ({
  width, height, data: new Uint8ClampedArray(width * height * 4),
}));

function render(svg) {
  return new Resvg(svg).render().asPng();
}

function asData(png) {
  return { width: png.width, height: png.height, data: new Uint8ClampedArray(png.data) };
}

const references = layers.map(layer => layer[0].replace(' display="none"', "")).join("\n");
const layerResults = layers.map(([, name, visibility]) => {
  const svg = prefix + references + '</defs><use xlink:href="#' + name + '"/></svg>';
  const bytes = render(svg);
  fs.writeFileSync(path.join(pngDirectory, name + ".png"), bytes);
  const png = PNG.sync.read(bytes);
  assert.equal(png.width, 1600);
  assert.equal(png.height, 2200);
  let left = png.width, top = png.height, right = 0, bottom = 0;
  for (let y = 0; y < png.height; y++) {
    for (let x = 0; x < png.width; x++) {
      if (!png.data[4 * (y * png.width + x) + 3]) continue;
      left = Math.min(left, x);
      top = Math.min(top, y);
      right = Math.max(right, x + 1);
      bottom = Math.max(bottom, y + 1);
    }
  }
  assert.ok(right > left && bottom > top, name);
  assert.ok(left > 4 && top > 4 && right < png.width - 4 && bottom < png.height - 4, name);
  const width = right - left, height = bottom - top;
  const cropped = new PNG({ width, height });
  PNG.bitblt(png, cropped, left, top, width, height, 0, 0);
  return {
    name, left, top, right, bottom, opacity: 1, hidden: Boolean(visibility),
    blendMode: "normal", imageData: asData(cropped),
  };
});

const compositeBytes = render(source);
fs.writeFileSync(path.join(directory, "deepy-boy.png"), compositeBytes);
const composite = asData(PNG.sync.read(compositeBytes));
const psd = writePsdBuffer({
  width: composite.width, height: composite.height, imageData: composite,
  children: layerResults,
}, { noBackground: true });
fs.writeFileSync(path.join(directory, "deepy-boy.psd"), psd);
const manifest = {
  canvas: { width: 1600, height: 2200, coordinates: "px; origin top-left" },
  laterality: "L/R are from the character's perspective",
  stacking: "bottom-to-top; upper edges left/top inclusive, lower edges right/bottom exclusive",
  layers: layerResults.map(({ name, left, top, right, bottom, hidden }) => ({
    name, file: "layers/" + name + ".png", bounds: [left, top, right, bottom],
    visibleByDefault: !hidden,
  })),
};
fs.writeFileSync(path.join(directory, "layers.json"), JSON.stringify(manifest, null, 2) + "\n");
console.log("EXPORTED: 50 transparent PNG layers, composite and RGB8 PSD.");
