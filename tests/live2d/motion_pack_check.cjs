#!/usr/bin/env node
'use strict';

// Independent offline runtime check for the v1.2 motion/expression pack.
// It uses the official Cubism Core (passed in as the first argument) to load the
// exported moc3 and measures real vertex displacement while sampling the exported
// motion3/exp3 JSON. It does not render pixels and is not a DSH Go client test.
//
// Usage:
//   node tests/live2d/motion_pack_check.cjs <live2dcubismcore.min.js> <export-dir> [report.json]

const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');

const NEW_MOTIONS = new Set(['cozy_idle', 'curious_glance', 'sleepy_nod', 'hum_soft']);
const NEW_EXPRESSIONS = new Set(['soft_smile', 'drowsy', 'singing_joy']);
const ORIGINAL_MOTIONS = new Set(['wave_hello', 'work_focus', 'stretch']);
const ORIGINAL_EXPRESSIONS = new Set(['cheerful', 'bashful', 'puzzled']);

function sampleMotionCurve(segments, t) {
  assert.ok(Array.isArray(segments) && segments.length >= 2);
  let pos = 0;
  let previousT = segments[pos++];
  let previousV = segments[pos++];
  if (t <= previousT) return previousV;

  while (pos < segments.length) {
    const code = segments[pos++];
    let endT;
    let endV;
    if (code === 0) {
      endT = segments[pos++];
      endV = segments[pos++];
      assert.ok(Number.isFinite(endT) && Number.isFinite(endV));
      if (t <= endT) {
        const u = endT === previousT ? 1 : (t - previousT) / (endT - previousT);
        return previousV + (endV - previousV) * u;
      }
    } else if (code === 1) {
      const c1t = segments[pos++];
      const c1v = segments[pos++];
      const c2t = segments[pos++];
      const c2v = segments[pos++];
      endT = segments[pos++];
      endV = segments[pos++];
      assert.ok([c1t, c1v, c2t, c2v, endT, endV].every(Number.isFinite));
      if (t <= endT) {
        let lo = 0;
        let hi = 1;
        for (let i = 0; i < 64; i++) {
          const u = (lo + hi) / 2;
          const x = (1 - u) ** 3 * previousT + 3 * (1 - u) ** 2 * u * c1t
            + 3 * (1 - u) * u ** 2 * c2t + u ** 3 * endT;
          if (x < t) lo = u;
          else hi = u;
        }
        const u = (lo + hi) / 2;
        return (1 - u) ** 3 * previousV + 3 * (1 - u) ** 2 * u * c1v
          + 3 * (1 - u) * u ** 2 * c2v + u ** 3 * endV;
      }
    } else if (code === 2) {
      // Stepped: keep the previous value until the segment's end time.
      endT = segments[pos++];
      endV = segments[pos++];
      assert.ok(Number.isFinite(endT) && Number.isFinite(endV));
      if (t < endT) return previousV;
    } else if (code === 3) {
      // Inverse stepped: jump to the new value at the start of the segment.
      endT = segments[pos++];
      endV = segments[pos++];
      assert.ok(Number.isFinite(endT) && Number.isFinite(endV));
      if (t <= endT) return endV;
    } else {
      throw new Error(`unsupported motion segment code ${code}`);
    }
    previousT = endT;
    previousV = endV;
  }
  return previousV;
}

async function loadCore(corePath) {
  const context = {
    console,
    setTimeout,
    clearTimeout,
    setInterval,
    clearInterval,
    atob,
    btoa,
    document: { currentScript: { src: 'file:///core/live2dcubismcore.min.js' } },
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(corePath, 'utf8'), context, { filename: corePath });
  return context.Live2DCubismCore;
}

async function main() {
  const [corePath, exportDir, reportPath] = process.argv.slice(2);
  if (!corePath || !exportDir) {
    throw new Error('usage: node motion_pack_check.cjs <live2dcubismcore.min.js> <export-dir> [report.json]');
  }
  const core = await loadCore(corePath);
  const modelPath = path.join(exportDir, 'deepy-boy.moc3');
  const bytes = fs.readFileSync(modelPath);
  const raw = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
  let moc;
  for (let i = 0; i < 25; i++) {
    try {
      moc = core.Moc.fromArrayBuffer(raw);
      break;
    } catch (error) {
      if (i === 24) throw error;
      await new Promise(resolve => setTimeout(resolve, 100));
    }
  }
  const model = core.Model.fromMoc(moc);
  try {
    const parameters = model.parameters;
    const drawables = model.drawables;
    const ids = Array.from(parameters.ids);
    const drawableIds = Array.from(drawables.ids);
    const defaults = Float32Array.from(parameters.defaultValues);
    const minimums = Float32Array.from(parameters.minimumValues);
    const maximums = Float32Array.from(parameters.maximumValues);
    const defaultVertex = Array.from({ length: drawables.count }, (_, i) => Float32Array.from(drawables.vertexPositions[i]));
    const versionNumber = core.Version.csmGetVersion();
    const coreVersion = [versionNumber >>> 24, (versionNumber >>> 16) & 255, versionNumber & 65535].join('.');
    reset();
    model.update();
    // defaultVertex is captured after reset+update so the base is this model's own default pose.
    for (let i = 0; i < drawables.count; i++) defaultVertex[i] = Float32Array.from(drawables.vertexPositions[i]);

    function reset() {
      parameters.values.set(defaults);
      model.update();
    }

    function displacement(fatal = false) {
      let max = 0;
      let changed = 0;
      let bestDrawable = '';
      for (let i = 0; i < drawables.count; i++) {
        const before = defaultVertex[i];
        const after = drawables.vertexPositions[i];
        let d = 0;
        for (let j = 0; j < before.length; j++) {
          const diff = Math.abs(after[j] - before[j]);
          if (!Number.isFinite(diff)) throw new Error(`non-finite vertex after drawable ${drawableIds[i]}`);
          if (diff > d) d = diff;
        }
        if (d > 1e-5) changed++;
        if (d > max) {
          max = d;
          bestDrawable = drawableIds[i];
        }
      }
      if (fatal && !(max > 0)) throw new Error('the tested state made no measurable vertex change');
      return { max: Number(max.toFixed(6)), changed, drawable: bestDrawable };
    }

    const modelInfo = JSON.parse(fs.readFileSync(path.join(exportDir, 'deepy-boy.model3.json'), 'utf8'));
    const expressionNames = modelInfo.FileReferences.Expressions.map(each => each.Name);
    const motionNames = Object.keys(modelInfo.FileReferences.Motions ?? {});
    assert.deepEqual(new Set(motionNames), new Set([...ORIGINAL_MOTIONS, ...NEW_MOTIONS]));
    assert.deepEqual(new Set(expressionNames), new Set([...ORIGINAL_EXPRESSIONS, ...NEW_EXPRESSIONS]));
    assert.equal(drawables.count, 50);
    assert.equal(parameters.count, 20);

    const expressions = [];
    for (const entry of modelInfo.FileReferences.Expressions) {
      const doc = JSON.parse(fs.readFileSync(path.join(exportDir, entry.File), 'utf8'));
      assert.equal(doc.Type, 'Live2D Expression');
      reset();
      const applied = [];
      for (const parameter of doc.Parameters) {
        const idx = ids.indexOf(parameter.Id);
        assert.ok(idx >= 0, `missing parameter ${parameter.Id}`);
        assert.equal(parameter.Blend ?? 'Add', 'Overwrite', `this check only overwrites: ${parameter.Id}`);
        assert.ok(Number.isFinite(parameter.Value));
        assert.ok(parameter.Value >= minimums[idx] - 1e-6 && parameter.Value <= maximums[idx] + 1e-6,
          `${entry.Name} ${parameter.Id}=${parameter.Value} is out of range`);
        parameters.values[idx] = parameter.Value;
        applied.push(parameter.Id);
      }
      model.update();
      const d = displacement(NEW_EXPRESSIONS.has(entry.Name));
      expressions.push({
        name: entry.Name,
        isNew: NEW_EXPRESSIONS.has(entry.Name),
        file: entry.File,
        parameters: applied,
        maxVertexDisplacement: d.max,
        affectedDrawables: d.changed,
        mostMovedDrawable: d.drawable,
        fadeInTime: doc.FadeInTime,
        fadeOutTime: doc.FadeOutTime,
      });
    }

    const motions = [];
    for (const name of motionNames) {
      const file = modelInfo.FileReferences.Motions[name][0].File;
      const doc = JSON.parse(fs.readFileSync(path.join(exportDir, file), 'utf8'));
      assert.equal(doc.Version, 3);
      const duration = doc.Meta.Duration;
      const fps = doc.Meta.Fps;
      const loop = doc.Meta.Loop;
      assert.ok(Number.isFinite(duration) && duration > 0 && Number.isFinite(fps) && fps > 0);
      const curves = doc.Curves.filter(curve => curve.Target === 'Parameter');
      const curveIds = [];
      const ranges = new Map();
      const frames = Math.ceil(duration * fps);
      let worst = { max: 0, time: 0, changed: 0, drawable: '' };
      let firstValues = null;
      let lastValues = null;

      for (let frame = 0; frame <= frames; frame++) {
        const time = Math.min(duration, frame / fps);
        reset();
        const values = new Map();
        for (const curve of curves) {
          const idx = ids.indexOf(curve.Id);
          assert.ok(idx >= 0, `motion ${name}: missing parameter ${curve.Id}`);
          const value = sampleMotionCurve(curve.Segments, time);
          assert.ok(Number.isFinite(value), `motion ${name}: non-finite ${curve.Id} at ${time}`);
          assert.ok(value >= minimums[idx] - 1e-3 && value <= maximums[idx] + 1e-3,
            `motion ${name}: ${curve.Id}=${value} out of bounds at ${time}`);
          parameters.values[idx] = value;
          values.set(curve.Id, value);
          if (frame === 0) {
            curveIds.push(curve.Id);
            ranges.set(curve.Id, { min: value, max: value });
          } else {
            const range = ranges.get(curve.Id);
            range.min = Math.min(range.min, value);
            range.max = Math.max(range.max, value);
          }
        }
        model.update();
        if (frame === 0) firstValues = values;
        if (frame === frames) lastValues = values;
        const d = displacement(false);
        if (d.max > worst.max) worst = { max: d.max, time, changed: d.changed, drawable: d.drawable };
      }

      if (NEW_MOTIONS.has(name)) {
        assert.ok(worst.max > 0, `new motion ${name} did not move any vertex`);
        assert.ok(curveIds.length > 0);
      }
      let loopClosureMaxDelta = null;
      if (loop) {
        let delta = 0;
        for (const id of curveIds) delta = Math.max(delta, Math.abs(firstValues.get(id) - lastValues.get(id)));
        loopClosureMaxDelta = Number(delta.toFixed(9));
        assert.ok(delta < 1e-5, `looping motion ${name} does not close: ${delta}`);
      }
      motions.push({
        name,
        isNew: NEW_MOTIONS.has(name),
        file,
        duration,
        fps,
        loop,
        curveCount: curveIds.length,
        parameterIds: curveIds,
        parameterRanges: Object.fromEntries([...ranges].map(([id, r]) => [id, [Number(r.min.toFixed(6)), Number(r.max.toFixed(6))]])),
        sampleCount: frames + 1,
        maxVertexDisplacement: worst.max,
        peakTime: Number(worst.time.toFixed(4)),
        affectedDrawablesAtPeak: worst.changed,
        mostMovedDrawable: worst.drawable,
        allSamplesInRange: true,
        loopClosureMaxDelta,
      });
    }

    const report = {
      check: 'Mochi v1.2.0-rc.1 motion pack — Cubism Core model + exported motion/expression data',
      coreVersion,
      mocBytes: bytes.length,
      mocSha256: require('node:crypto').createHash('sha256').update(bytes).digest('hex'),
      parameterCount: parameters.count,
      drawableCount: drawables.count,
      expressionCount: expressions.length,
      motionCount: motions.length,
      newExpressionNames: [...NEW_EXPRESSIONS],
      newMotionNames: [...NEW_MOTIONS],
      expressions,
      motions,
      boundary: 'Offline Core + JSON sampling only. Not GPU rendering, not WebView/DSH Go stage, not a final aesthetic acceptance.',
    };
    const text = JSON.stringify(report, null, 2) + '\n';
    if (reportPath) fs.writeFileSync(reportPath, text);
    process.stdout.write(text);
  } finally {
    model.release();
    moc._release();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
