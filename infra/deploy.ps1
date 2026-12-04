param(
  [string]$ResourceGroup = "rg-bienal-prod",
  [string]$Location = "brazilsouth",
  [string]$MySqlLocation = "chilecentral",
  [string]$GitHubOwner = "marianoinsa",
  [string]$ImageTag = "latest",
  [string]$RunMigrations = "false",
  [string]$RunSeeds = "false"
)

$ErrorActionPreference = "Stop"

function Read-DotEnvMap {
  param([string]$Path)
  $map = @{}
  if (-not (Test-Path $Path)) { return $map }
  foreach ($rawLine in Get-Content $Path) {
    $line = $rawLine.Trim()
    if (-not $line -or $line.StartsWith("#")) { continue }
    $idx = $line.IndexOf("=")
    if ($idx -lt 1) { continue }
    $key = $line.Substring(0, $idx).Trim()
    $val = $line.Substring($idx + 1).Trim()
    if (($val.StartsWith('"') -and $val.EndsWith('"')) -or ($val.StartsWith("'") -and $val.EndsWith("'"))) {
      $val = $val.Substring(1, $val.Length - 2)
    }
    $map[$key] = $val
  }
  return $map
}

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendEnv = Read-DotEnvMap (Join-Path $repoRoot "backend\.env")
$frontendEnv = Read-DotEnvMap (Join-Path $repoRoot "frontend\.env")

function Get-SecretValue {
  param([string]$EnvName, [hashtable]$Primary, [hashtable]$Secondary)
  $v = [Environment]::GetEnvironmentVariable($EnvName)
  if ($v) { return $v }
  if ($Primary.ContainsKey($EnvName) -and $Primary[$EnvName]) { return $Primary[$EnvName] }
  if ($Secondary.ContainsKey($EnvName) -and $Secondary[$EnvName]) { return $Secondary[$EnvName] }
  return $null
}

$mysqlAdminPassword = Get-SecretValue "AZURE_MYSQL_PASSWORD" $backendEnv $frontendEnv
$secretKey = Get-SecretValue "SECRET_KEY" $backendEnv $frontendEnv
$secretKeyQr = Get-SecretValue "SECRET_KEY_QR" $backendEnv $frontendEnv
$nextAuthSecret = Get-SecretValue "SECRET" $frontendEnv $backendEnv
$cloudinaryCloudName = Get-SecretValue "CLOUDINARY_CLOUD_NAME" $backendEnv $frontendEnv
$cloudinaryApiKey = Get-SecretValue "CLOUDINARY_API_KEY" $backendEnv $frontendEnv
$cloudinaryApiSecret = Get-SecretValue "CLOUDINARY_API_SECRET" $backendEnv $frontendEnv

if (-not $mysqlAdminPassword -or -not $secretKey -or -not $secretKeyQr -or -not $nextAuthSecret -or -not $cloudinaryCloudName -or -not $cloudinaryApiKey -or -not $cloudinaryApiSecret) {
  throw "Faltan secretos requeridos (AZURE_MYSQL_PASSWORD, SECRET_KEY, SECRET_KEY_QR, SECRET, CLOUDINARY_*) en variables de entorno o .env."
}

foreach ($ns in @("Microsoft.App", "Microsoft.OperationalInsights", "Microsoft.ManagedIdentity", "Microsoft.DBforMySQL")) {
  $state = az provider show --namespace $ns --query registrationState -o tsv
  if ($state -ne "Registered") {
    Write-Host "Registrando provider $ns..."
    az provider register --namespace $ns --wait | Out-Null
  }
}

Write-Host "Asegurando Resource Group $ResourceGroup en $Location..."
az group create --name $ResourceGroup --location $Location -o none

$ownerLc = $GitHubOwner.ToLowerInvariant()
$backendImage = "ghcr.io/${ownerLc}/bienal-backend:${ImageTag}"
$frontendImage = "ghcr.io/${ownerLc}/bienal-frontend:${ImageTag}"
$templateFile = Join-Path $PSScriptRoot "main.bicep"

Write-Host "Desplegando infraestructura Bicep ($ImageTag)..."
$tmpParams = [System.IO.Path]::GetTempFileName()
try {
  @{
    location            = @{ value = $Location }
    mysqlLocation       = @{ value = $MySqlLocation }
    backendImage        = @{ value = $backendImage }
    frontendImage       = @{ value = $frontendImage }
    mysqlAdminPassword  = @{ value = $mysqlAdminPassword }
    secretKey           = @{ value = $secretKey }
    secretKeyQr         = @{ value = $secretKeyQr }
    nextAuthSecret      = @{ value = $nextAuthSecret }
    cloudinaryCloudName = @{ value = $cloudinaryCloudName }
    cloudinaryApiKey    = @{ value = $cloudinaryApiKey }
    cloudinaryApiSecret = @{ value = $cloudinaryApiSecret }
    runMigrations       = @{ value = $RunMigrations }
    runSeeds            = @{ value = $RunSeeds }
  } | ConvertTo-Json -Depth 4 | Set-Content -Path $tmpParams -Encoding UTF8

  $outputs = az deployment group create `
    --resource-group $ResourceGroup `
    --template-file $templateFile `
    --parameters "@$tmpParams" `
    --query "properties.outputs" `
    -o json | ConvertFrom-Json
} finally {
  Remove-Item -Path $tmpParams -Force -ErrorAction SilentlyContinue
}

if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

[PSCustomObject]@{
  frontendUrl     = $outputs.frontendUrl.value
  backendUrl      = $outputs.backendUrl.value
  mysqlFqdn       = $outputs.mysqlFqdn.value
  oidcClientId    = $outputs.oidcClientId.value
  oidcPrincipalId = $outputs.oidcPrincipalId.value
  environmentName = $outputs.environmentName.value
} | ConvertTo-Json
