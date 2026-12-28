param([switch]$Candidate)
$ErrorActionPreference = "Stop"
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
if (-not (Test-Path -LiteralPath $compiler)) { throw 'Existing .NET Framework compiler unavailable.' }
$suffix = if ($Candidate) { [string][char]0x5019 + [char]0x9009 } else { '' }
$target = Join-Path $PSScriptRoot (([string][char]0x684C) + [char]0x5BA0 + $suffix + '.exe')
$names = 'Program.cs', 'PlayRules.cs', 'PetPlay.cs', 'PlayArt.cs', 'Photo.cs', 'Companion.cs', 'Sprites.cs', 'Studio.cs', 'PetMenu.cs', 'Motion.cs', 'Portal.cs', 'Peek.cs', 'DesktopFold.cs', 'AgEvent.cs'
$inputs = $names | ForEach-Object { Join-Path $PSScriptRoot $_ }
& $compiler /nologo /codepage:65001 /utf8output /optimize+ /target:winexe /platform:anycpu /warn:4 /reference:System.Windows.Forms.dll /reference:System.Drawing.dll /reference:System.Web.Extensions.dll "/out:$target" $inputs
if ($LASTEXITCODE -ne 0) { throw 'Build failed.' }
Get-Item -LiteralPath $target | Select-Object -Property FullName, Length
