param(
  [string]$Version = "2.0.0"
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$nativeDir = $PSScriptRoot
$libsDir = Join-Path $nativeDir "libs"
$outDir = Join-Path $root ("releases\v" + $Version)
New-Item -ItemType Directory -Force -Path $outDir, $libsDir | Out-Null

if (-not (Test-Path (Join-Path $libsDir "Microsoft.Web.WebView2.Core.dll"))) {
  Write-Host "Downloading Microsoft.Web.WebView2 SDK DLLs from NuGet..."
  $nupkg = Join-Path $env:TEMP "Microsoft.Web.WebView2.nupkg.zip"
  $extract = Join-Path $env:TEMP ("wv2-extract-" + [guid]::NewGuid().ToString("N"))
  [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
  Invoke-WebRequest -Uri "https://www.nuget.org/api/v2/package/Microsoft.Web.WebView2/1.0.2903.40" -OutFile $nupkg -UseBasicParsing
  Expand-Archive -Path $nupkg -DestinationPath $extract -Force
  Copy-Item "$extract\lib\net462\Microsoft.Web.WebView2.Core.dll" $libsDir -Force
  Copy-Item "$extract\lib\net462\Microsoft.Web.WebView2.WinForms.dll" $libsDir -Force
  Copy-Item "$extract\runtimes\win-x64\native\WebView2Loader.dll" $libsDir -Force
  Remove-Item $nupkg, $extract -Recurse -Force -ErrorAction SilentlyContinue
}

$csc = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe"
if (-not (Test-Path $csc)) { throw "csc.exe not found at $csc" }

$makeappx = @(
  "$env:LOCALAPPDATA\electron-builder\Cache\winCodeSign\winCodeSign-2.6.0\windows-10\x64\makeappx.exe"
) + @(
  Get-ChildItem "C:\Program Files (x86)\Windows Kits\10\bin" -Recurse -Filter "makeappx.exe" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -match "\\x64\\makeappx\.exe$" } |
    Sort-Object FullName -Descending |
    Select-Object -ExpandProperty FullName
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $makeappx) { throw "makeappx.exe not found" }

$coreDll = Join-Path $libsDir "Microsoft.Web.WebView2.Core.dll"
$wfDll   = Join-Path $libsDir "Microsoft.Web.WebView2.WinForms.dll"
$loader  = Join-Path $libsDir "WebView2Loader.dll"
$indexHtml = Join-Path $root "index.html"
$i18nJs    = Join-Path $root "i18n.js"
$iconIco   = Join-Path $root "icon.ico"
$srcCs     = Join-Path $nativeDir "Program.cs"

# 1. Build single-file portable 1MB-MD-Viewer.exe (embeds DLLs + HTML + JS + ICO -> < 1 MB!)
$portableExe = Join-Path $outDir "1MB-MD-Viewer.exe"
Write-Host "Compiling single-file portable $portableExe ..."
& $csc /nologo /target:winexe /platform:x64 /optimize+ `
  "/out:$portableExe" `
  "/win32icon:$iconIco" `
  "/reference:System.dll" `
  "/reference:System.Core.dll" `
  "/reference:System.Drawing.dll" `
  "/reference:System.Windows.Forms.dll" `
  "/reference:System.Web.Extensions.dll" `
  "/reference:$coreDll" `
  "/reference:$wfDll" `
  "/resource:$coreDll,Microsoft.Web.WebView2.Core.dll" `
  "/resource:$wfDll,Microsoft.Web.WebView2.WinForms.dll" `
  "/resource:$loader,WebView2Loader.dll" `
  "/resource:$indexHtml,index.html" `
  "/resource:$i18nJs,i18n.js" `
  "/resource:$iconIco,icon.ico" `
  "$srcCs"
if ($LASTEXITCODE -ne 0) { throw "csc portable compile failed" }

# 2. Build ultra-thin MSIX payload executable (no duplicate embedded bytes — files sit beside exe in MSIX!)
$stage = Join-Path $env:TEMP ("msix-v2-" + [guid]::NewGuid().ToString("N"))
$assetsDir = Join-Path $stage "Assets"
New-Item -ItemType Directory -Force -Path $assetsDir | Out-Null

try {
  $msixExe = Join-Path $stage "MinimalMDViewer.exe"
  Write-Host "Compiling MSIX executable $msixExe ..."
  & $csc /nologo /target:winexe /platform:x64 /optimize+ `
    "/out:$msixExe" `
    "/win32icon:$iconIco" `
    "/reference:System.dll" `
    "/reference:System.Core.dll" `
    "/reference:System.Drawing.dll" `
    "/reference:System.Windows.Forms.dll" `
    "/reference:System.Web.Extensions.dll" `
    "/reference:$coreDll" `
    "/reference:$wfDll" `
    "$srcCs"
  if ($LASTEXITCODE -ne 0) { throw "csc msix compile failed" }

  Copy-Item $coreDll, $wfDll, $loader, $indexHtml, $i18nJs, $iconIco $stage -Force

  $appxIconsDir = Join-Path $root "build\appx"
  foreach ($ico in @("StoreLogo.png", "Square44x44Logo.png", "Square150x150Logo.png", "Wide310x150Logo.png")) {
    Copy-Item (Join-Path $appxIconsDir $ico) (Join-Path $assetsDir $ico) -Force
  }

  $manifest = @"
<?xml version="1.0" encoding="utf-8"?>
<Package
  xmlns="http://schemas.microsoft.com/appx/manifest/foundation/windows10"
  xmlns:uap="http://schemas.microsoft.com/appx/manifest/uap/windows10"
  xmlns:rescap="http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities"
  IgnorableNamespaces="uap rescap">

  <Identity
    Name="Suimoin.MinimalMDViewer"
    Publisher="CN=E870586B-DE4E-41BC-9679-7A8535E70D81"
    Version="$Version.0"
    ProcessorArchitecture="x64" />

  <Properties>
    <DisplayName>1MB MD Viewer</DisplayName>
    <PublisherDisplayName>Suimoin</PublisherDisplayName>
    <Logo>Assets\StoreLogo.png</Logo>
  </Properties>

  <Dependencies>
    <TargetDeviceFamily Name="Windows.Desktop" MinVersion="10.0.19041.0" MaxVersionTested="10.0.26100.0" />
  </Dependencies>

  <Resources>
    <Resource Language="en-US" />
    <Resource Language="zh-Hans" />
    <Resource Language="hi" />
    <Resource Language="es" />
    <Resource Language="fr" />
    <Resource Language="ar" />
    <Resource Language="bn" />
    <Resource Language="pt-BR" />
    <Resource Language="ru" />
    <Resource Language="ur" />
    <Resource Language="id" />
    <Resource Language="de" />
    <Resource Language="ja" />
    <Resource Language="ko-KR" />
    <Resource Language="vi" />
  </Resources>

  <Applications>
    <Application Id="MinimalMDViewer"
      Executable="MinimalMDViewer.exe"
      EntryPoint="Windows.FullTrustApplication">
      <uap:VisualElements
        DisplayName="1MB MD Viewer"
        Description="Ultra-light under-1MB offline Markdown, PDF and Image Viewer"
        BackgroundColor="#1c1c1a"
        Square150x150Logo="Assets\Square150x150Logo.png"
        Square44x44Logo="Assets\Square44x44Logo.png">
        <uap:DefaultTile Wide310x150Logo="Assets\Wide310x150Logo.png" />
      </uap:VisualElements>
      <Extensions>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="markdown">
            <uap:DisplayName>Markdown Document</uap:DisplayName>
            <uap:SupportedFileTypes>
              <uap:FileType>.md</uap:FileType>
              <uap:FileType>.markdown</uap:FileType>
              <uap:FileType>.mdown</uap:FileType>
              <uap:FileType>.mkd</uap:FileType>
            </uap:SupportedFileTypes>
          </uap:FileTypeAssociation>
        </uap:Extension>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="pdf">
            <uap:DisplayName>PDF Document</uap:DisplayName>
            <uap:SupportedFileTypes>
              <uap:FileType>.pdf</uap:FileType>
            </uap:SupportedFileTypes>
          </uap:FileTypeAssociation>
        </uap:Extension>
        <uap:Extension Category="windows.fileTypeAssociation">
          <uap:FileTypeAssociation Name="images">
            <uap:DisplayName>Image File</uap:DisplayName>
            <uap:SupportedFileTypes>
              <uap:FileType>.png</uap:FileType>
              <uap:FileType>.jpg</uap:FileType>
              <uap:FileType>.jpeg</uap:FileType>
              <uap:FileType>.webp</uap:FileType>
              <uap:FileType>.gif</uap:FileType>
              <uap:FileType>.bmp</uap:FileType>
              <uap:FileType>.svg</uap:FileType>
              <uap:FileType>.avif</uap:FileType>
            </uap:SupportedFileTypes>
          </uap:FileTypeAssociation>
        </uap:Extension>
      </Extensions>
    </Application>
  </Applications>

  <Capabilities>
    <rescap:Capability Name="runFullTrust" />
  </Capabilities>
</Package>
"@

  [System.IO.File]::WriteAllText((Join-Path $stage "AppxManifest.xml"), $manifest, (New-Object System.Text.UTF8Encoding $false))

  $outMsix = Join-Path $outDir ("1MB-MD-Viewer-" + $Version + ".msix")
  Write-Host "Packing Store MSIX $outMsix ..."
  & $makeappx pack /d $stage /p $outMsix /o
  if ($LASTEXITCODE -ne 0) { throw "makeappx failed with exit code $LASTEXITCODE" }
} finally {
  if (Test-Path $stage) { Remove-Item $stage -Recurse -Force }
}

Get-ChildItem $outDir | Select-Object Name, @{N="SizeKB";E={[math]::Round($_.Length/1KB,1)}}, @{N="SizeMB";E={[math]::Round($_.Length/1MB,2)}}
