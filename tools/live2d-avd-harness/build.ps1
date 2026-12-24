#requires -Version 5.1
<#
  构建小鲸童 Live2D 单页面验收器 APK（纯 javac + aapt2 + d8 + zipalign + apksigner，无需 Gradle）。
  用法（PowerShell）：
    $env:ANDROID_SDK_ROOT = '...\android-tools\sdk'
    $env:JAVA_HOME = '...\android-tools\jdk\jdk-21.0.13.1+2'
    powershell -File build.ps1
  产物：dist\deepy-live2d-harness-x86_64.apk（debug 签名，仅测试用）
#>
param(
  [string]$Sdk = $env:ANDROID_SDK_ROOT,
  [string]$JavaHome = $env:JAVA_HOME,
  [string]$OutDir = (Join-Path $PSScriptRoot 'dist')
)
# 原生 exe（keytool/apksigner 等）会把普通提示写 stderr；PS 5.1 在 Stop 下会误判为终止错误。
# 因此统一用退出码判定失败，而不是依赖 stderr。
$ErrorActionPreference = 'Continue'
if (-not $Sdk) { $Sdk = 'C:\Users\Oreki\dsh-go-work\workspace\android-tools\sdk' }
if (-not $JavaHome) { $JavaHome = 'C:\Users\Oreki\dsh-go-work\workspace\android-tools\jdk\jdk-21.0.13.1+2' }
# build-tools 34.0.0 的 D8 8.2.2 在本机 JDK 21 产生的匿名类上会 NPE；35.0.0 的 D8 正常。
$bt = Join-Path $Sdk 'build-tools\35.0.0'
$androidJar = Join-Path $Sdk 'platforms\android-34\android.jar'
foreach ($p in @($bt, $androidJar, (Join-Path $JavaHome 'bin\javac.exe'))) {
  if (-not (Test-Path $p)) { throw "缺少构建工具：$p" }
}
$env:JAVA_HOME = $JavaHome
$env:PATH = "$JavaHome\bin;$bt;$env:PATH"
$build = Join-Path $PSScriptRoot 'build'
$gen = Join-Path $build 'gen'
$classes = Join-Path $build 'classes'
$dex = Join-Path $build 'dex'
if (Test-Path $build) { Remove-Item -Recurse -Force $build }
New-Item -ItemType Directory -Force $gen, $classes, $dex, $OutDir | Out-Null

Write-Host '[1/7] aapt2 link ...'
$unsigned = Join-Path $build 'unsigned.apk'
& "$bt\aapt2.exe" link -o $unsigned -I $androidJar --manifest (Join-Path $PSScriptRoot 'AndroidManifest.xml') -A (Join-Path $PSScriptRoot 'assets') --java $gen --min-sdk-version 26 --target-sdk-version 34
if ($LASTEXITCODE -ne 0) { throw 'aapt2 link failed' }

Write-Host '[2/7] javac ...'
$src = Join-Path $PSScriptRoot 'src\com\oreki\deepyboy\harness\MainActivity.java'
& "$JavaHome\bin\javac.exe" -encoding UTF-8 -source 8 -target 8 -Xlint:-options -classpath $androidJar -d $classes $src
if ($LASTEXITCODE -ne 0) { throw 'javac failed' }

Write-Host '[3/7] d8 ...'
$classFiles = Get-ChildItem -Recurse -File (Join-Path $classes 'com') -Filter '*.class' | ForEach-Object { $_.FullName }
& "$bt\d8.bat" --release --min-api 26 --lib $androidJar --output $dex @classFiles
if ($LASTEXITCODE -ne 0) { throw 'd8 failed' }

Write-Host '[4/7] add classes.dex ...'
$unaligned = Join-Path $build 'unaligned.apk'
$py = @'
import sys, zipfile
src, dex, out = sys.argv[1:4]
zin = zipfile.ZipFile(src, 'r')
zout = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
for i in zin.infolist():
    zout.writestr(i, zin.read(i.filename))
zout.write(dex, 'classes.dex')
zout.close(); zin.close()
'@
$pyFile = Join-Path $build 'add_dex.py'
Set-Content -Encoding UTF8 $pyFile $py
python $pyFile $unsigned (Join-Path $dex 'classes.dex') $unaligned
if ($LASTEXITCODE -ne 0) { throw 'add dex failed' }

Write-Host '[5/7] zipalign ...'
$aligned = Join-Path $build 'aligned.apk'
& "$bt\zipalign.exe" -f -p 4 $unaligned $aligned
if ($LASTEXITCODE -ne 0) { throw 'zipalign failed' }

Write-Host '[6/7] key + apksigner ...'
$ks = Join-Path $build 'debug.keystore'
& "$JavaHome\bin\keytool.exe" -genkeypair -v -keystore $ks -storepass android -alias androiddebugkey -keypass android -dname 'CN=Deepy Harness,O=Oreki,C=CN' -keyalg RSA -keysize 2048 -validity 10000 2>$null | Out-Null
$outApk = Join-Path $OutDir 'deepy-live2d-harness-x86_64.apk'
& "$bt\apksigner.bat" sign --ks $ks --ks-pass pass:android --key-pass pass:android --out $outApk $aligned
if ($LASTEXITCODE -ne 0) { throw 'apksigner failed' }

Write-Host '[7/7] verify ...'
& "$bt\apksigner.bat" verify --verbose --print-certs $outApk | Select-Object -First 12
& "$bt\aapt2.exe" dump badging $outApk | Select-Object -First 10
$h = (Get-FileHash $outApk -Algorithm SHA256).Hash.ToLower()
$len = (Get-Item $outApk).Length
Write-Host "APK: $outApk ($len bytes) sha256=$h"
Set-Content -Encoding ASCII (Join-Path $OutDir 'SHA256SUMS.txt') "$h  deepy-live2d-harness-x86_64.apk"

