# Mocked Docker tests for setup-real.ps1. No real Docker or production files used.
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$tmp=Join-Path ([IO.Path]::GetTempPath()) ('sass-setup-qa-'+[guid]::NewGuid().ToString('N'))
$priorLocation=Get-Location
$priorCompose=$env:COMPOSE_PROJECT_NAME
try {
  New-Item -ItemType Directory -Path (Join-Path $tmp 'scripts'),(Join-Path $tmp 'server') -Force | Out-Null
  Copy-Item (Join-Path $PSScriptRoot 'setup-real.ps1') (Join-Path $tmp 'scripts/setup-real.ps1')
  $script:fakeVolumeNames=@('sass_hrm_real_sass_hrm_mysql_data')
  $script:fakeDockerExit=0
  function docker {
    if ($args.Count -lt 2 -or $args[0] -ne 'volume' -or $args[1] -ne 'ls') { throw 'Unexpected Docker command in mocked test.' }
    $global:LASTEXITCODE=$script:fakeDockerExit
    $script:fakeVolumeNames
  }
  function Assert-NoConfig {
    if ((Test-Path (Join-Path $tmp '.env')) -or (Test-Path (Join-Path $tmp 'server/.env'))) { throw 'A refused setup created files.' }
  }
  function Expect-Refusal([string]$expected) {
    $refused=$false
    try { & (Join-Path $tmp 'scripts/setup-real.ps1') } catch { if ($_.Exception.Message -notmatch $expected) { throw }; $refused=$true }
    if (-not $refused) { throw 'Setup should have been refused.' }
  }
  Expect-Refusal 'existing SASS HRM MySQL volume'; Assert-NoConfig
  $env:COMPOSE_PROJECT_NAME='custom_qa'
  $script:fakeVolumeNames=@('custom_qa_sass_hrm_mysql_data')
  Expect-Refusal 'existing SASS HRM MySQL volume'; Assert-NoConfig
  $script:fakeVolumeNames=@(); $script:fakeDockerExit=1
  Expect-Refusal 'Start Docker Desktop'; Assert-NoConfig
  $script:fakeDockerExit=0
  & (Join-Path $tmp 'scripts/setup-real.ps1')
  $compose=Join-Path $tmp '.env';$api=Join-Path $tmp 'server/.env'
  if (-not (Test-Path $compose) -or -not (Test-Path $api)) { throw 'New empty instance did not create configuration.' }
  $hash1=(Get-FileHash $compose -Algorithm SHA256).Hash;$hash2=(Get-FileHash $api -Algorithm SHA256).Hash
  Expect-Refusal 'Existing configuration detected'
  if ((Get-FileHash $compose -Algorithm SHA256).Hash -ne $hash1 -or (Get-FileHash $api -Algorithm SHA256).Hash -ne $hash2) { throw 'Existing configuration changed.' }
  Write-Host 'PASS: existing/default/custom volume protection, unavailable Docker refusal, new config creation and no-overwrite safety.'
} finally {
  Set-Location $priorLocation
  $env:COMPOSE_PROJECT_NAME=$priorCompose
  if (Test-Path $tmp) { Remove-Item -LiteralPath $tmp -Recurse -Force }
}
