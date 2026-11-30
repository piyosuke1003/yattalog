#requires -Version 7.3
param(
    [Parameter(Mandatory)][string]$SigningStore,
    [Parameter(Mandatory)][string]$PasswordFile,
    [string]$SdkRoot=$env:ANDROID_HOME,
    [string]$JavaRoot=$env:JAVA_HOME,
    [string]$BuildToolsVersion='36.0.0'
)
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
if (!$SdkRoot -or !$JavaRoot) { throw 'Set ANDROID_HOME and JAVA_HOME, or pass SdkRoot and JavaRoot.' }
$android = Join-Path (Split-Path $PSScriptRoot) 'android'
$bt = Join-Path $SdkRoot "build-tools/$BuildToolsVersion"
$jar = Join-Path $SdkRoot 'platforms/android-36/android.jar'
$jdk = Join-Path $JavaRoot 'bin'
$b = Join-Path ([IO.Path]::GetTempPath()) ("yattalog-build-" + [guid]::NewGuid())
New-Item -Force -ItemType Directory "$b/classes","$b/gen","$b/dex" | Out-Null
& "$bt/aapt2.exe" compile --dir "$android/res" -o "$b/res.zip"
& "$bt/aapt2.exe" link -I $jar --manifest "$android/AndroidManifest.xml" -A "$android/assets" --java "$b/gen" -o "$b/base.apk" "$b/res.zip"
$classes=@((Get-ChildItem $android -File -Filter *.java).FullName) + @((Get-ChildItem "$b/gen" -Recurse -Filter *.java).FullName)
& "$jdk/javac.exe" -encoding UTF-8 --release 8 -classpath $jar -d "$b/classes" $classes
& "$jdk/jar.exe" cf "$b/classes.jar" -C "$b/classes" .
& "$jdk/java.exe" -cp "$bt/lib/d8.jar" com.android.tools.r8.D8 --release --lib $jar --min-api 24 --output "$b/dex" "$b/classes.jar"
& "$jdk/jar.exe" uf "$b/base.apk" -C "$b/dex" classes.dex
& "$bt/zipalign.exe" -f 4 "$b/base.apk" "$b/aligned.apk"
& "$jdk/java.exe" -jar "$bt/lib/apksigner.jar" sign --ks $SigningStore --ks-pass "file:$PasswordFile" --out "$b/Yattalog.apk" "$b/aligned.apk"
& "$jdk/java.exe" -jar "$bt/lib/apksigner.jar" verify --verbose --print-certs "$b/Yattalog.apk"
& "$bt/aapt.exe" dump badging "$b/Yattalog.apk" | Select-String '^package:|^sdkVersion:|^targetSdkVersion:'

Write-Output "$b/Yattalog.apk"
