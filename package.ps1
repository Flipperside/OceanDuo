param([string]$Destination=$PSScriptRoot)
$ErrorActionPreference='Stop'
$Destination = (Resolve-Path -LiteralPath $Destination).Path
foreach ($language in 'EN','RU') {
    & "$PSScriptRoot\build.ps1" -Language $language
    $base = "OceanDuo-2.0-$language"
    $archive = Join-Path $Destination "$base.zip"
    Compress-Archive -LiteralPath "$PSScriptRoot\OceanDuo-Setup.exe","$PSScriptRoot\$base.txt" -DestinationPath $archive -CompressionLevel Optimal -Force
    Get-FileHash -LiteralPath $archive
}
