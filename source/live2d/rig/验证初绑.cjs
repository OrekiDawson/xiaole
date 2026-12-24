'use strict';
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');

async function 验证(核心路径, 模型路径) {
  const 上下文 = { console, setTimeout, clearTimeout, setInterval, clearInterval, atob, btoa,
    document: { currentScript: { src: 'file:///core/live2dcubismcore.min.js' } } };
  vm.createContext(上下文);
  vm.runInContext(fs.readFileSync(核心路径, 'utf8'), 上下文, { filename: 核心路径 });
  const 核心 = 上下文.Live2DCubismCore;
  assert.ok(核心);
  const 字节 = fs.readFileSync(模型路径);
  assert.equal(字节.subarray(0, 4).toString('ascii'), 'MOC3');
  上下文.模型字节 = Array.from(字节);
  const 内容 = vm.runInContext('Uint8Array.from(模型字节).buffer', 上下文);
  let 原型;
  for (let 次数 = 0; 次数 < 25; 次数++) {
    try { 原型 = 核心.Moc.fromArrayBuffer(内容); break; }
    catch (异常) { if (次数 === 24 || !String(异常).includes('apply')) throw 异常; }
    await new Promise(resolve => setTimeout(resolve, 100));
  }
  assert.ok(原型, 'Core 无法加载导出模型');
  const 模型 = 核心.Model.fromMoc(原型);
  assert.ok(模型);
  try {
    const 参数 = 模型.parameters;
    const 网格 = 模型.drawables;
    assert.equal(网格.count, 50);
    const 测试 = (参数名, 网格名, 值) => {
      参数.values.set(参数.defaultValues);
      模型.update();
      const i = Array.from(参数.ids).indexOf(参数名);
      const j = Array.from(网格.ids).indexOf(网格名);
      assert.ok(i >= 0 && j >= 0);
      const 初始 = Array.from(网格.vertexPositions[j]);
      参数.values[i] = 值;
      模型.update();
      const 位移 = 初始.reduce((max,v,k) => Math.max(max,Math.abs(v-网格.vertexPositions[j][k])),0);
      assert.ok(位移 > 0.0001, 网格名 + ' 未产生位移');
      return { 参数名, 网格名, 位移 };
    };
    const 参数名表 = Array.from(参数.ids);
    const 补充 = 参数名表.includes('ParamBreath') ? [
      测试('ParamAngleX','ArtMesh_24_face_base',30),
      测试('ParamAngleY','ArtMesh_24_face_base',30),
      测试('ParamBreath','ArtMesh_21_whale_patch',1),
      测试('ParamEyeBallX','ArtMesh_31_R_iris',1),
      测试('ParamMouthOpenY','ArtMesh_42_lower_lip',1),
      测试('ParamMouthForm','ArtMesh_41_upper_lip',1),
      测试('ParamWaveArm','ArtMesh_14_L_hand',1),
    ] : [];
    if (补充.length) {
      参数.values.set(参数.defaultValues);
      模型.update();
      for (const 部件 of ['47_headphones','48_tablet','49_R_grip_hand','50_L_grip_hand']) {
        const 序号 = Array.from(网格.ids).indexOf('ArtMesh_' + 部件);
        assert.equal(网格.opacities[序号], 0, 部件 + ' 默认应隐藏');
      }
      const 虹膜 = Array.from(网格.ids).indexOf('ArtMesh_31_R_iris');
      const 眼白 = Array.from(网格.ids).indexOf('ArtMesh_29_R_eye_white');
      assert.ok(Array.from(网格.masks[虹膜]).includes(眼白), '虹膜应被眼白遮罩');
      if (参数名表.includes('ParamWorkTablet')) {
        补充.push(
          测试('ParamWorkTablet','ArtMesh_15_R_forearm',1),
          测试('ParamWorkTablet','ArtMesh_16_L_forearm',1),
        );
        const 透明度 = (部件) => 网格.opacities[Array.from(网格.ids).indexOf('ArtMesh_' + 部件)];
        for (const 部件 of ['48_tablet','49_R_grip_hand','50_L_grip_hand']) assert.equal(透明度(部件),1);
        for (const 部件 of ['13_R_hand','14_L_hand','47_headphones']) assert.equal(透明度(部件),0);
      }
    }
    const 编码 = 核心.Version.csmGetVersion();
    console.log(JSON.stringify({ core: [编码>>>24,(编码>>>16)&255,编码&65535].join('.'),
      meshes: 网格.count, parameters: Array.from(参数.ids), verified: [
        测试('ParamAngleZ','ArtMesh_24_face_base',30),
        测试('ParamEyeLOpen','ArtMesh_36_L_upper_lid',0),
        测试('ParamEyeROpen','ArtMesh_35_R_upper_lid',0),
        ...补充,
      ] }, null, 2));
  } finally { 模型.release(); 原型._release(); }
}

验证(process.argv[2], process.argv[3]).catch(error => { console.error(error); process.exitCode = 1; });
