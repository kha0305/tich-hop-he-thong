param(
    [string]$OutFile = ".env",
    [string]$GeminiApiKey = "",
    [switch]$Force,
    [switch]$NonInteractive
)

$ErrorActionPreference = "Stop"

if (-not $Force -and (Test-Path $OutFile)) {
    Write-Host "Đã tồn tại tệp $OutFile, giữ nguyên không ghi đè (dùng -Force nếu muốn tạo lại)."
    exit 0
}

function New-RandomHex([int]$ByteCount) {
    $bytes = New-Object byte[] $ByteCount
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $rng.GetBytes($bytes)
    } finally {
        $rng.Dispose()
    }
    return ([System.BitConverter]::ToString($bytes) -replace "-", "").ToLowerInvariant()
}

if (-not $GeminiApiKey -and -not $NonInteractive) {
    $GeminiApiKey = (Read-Host "Nhập GEMINI_API_KEY (nhấn Enter để bỏ qua và dùng chế độ fallback)").Trim()
}

$lines = @(
    "APP_ENV=development"
    "APP_NAME=abc-retail-integration"
    "POSTGRES_USER=postgres"
    "POSTGRES_PASSWORD=pg_$(New-RandomHex 8)"
    "ORDER_DB_PASSWORD=ord_$(New-RandomHex 8)"
    "WMS_DB_PASSWORD=wms_$(New-RandomHex 8)"
    "CRM_DB_PASSWORD=crm_$(New-RandomHex 8)"
    "TMS_DB_PASSWORD=tms_$(New-RandomHex 8)"
    "RABBITMQ_DEFAULT_USER=guest"
    "RABBITMQ_DEFAULT_PASS=rmq_$(New-RandomHex 8)"
    "JWT_SECRET=jwt_$(New-RandomHex 24)"
    "INTERNAL_API_KEY=key_$(New-RandomHex 16)"
    "AUTH_CLIENT_ID=ecommerce-web-01"
    "AUTH_CLIENT_SECRET=sec_$(New-RandomHex 12)"
    "ALLOW_TEST_ENDPOINTS=true"
    "GEMINI_API_KEY=$GeminiApiKey"
)

$target = if ([System.IO.Path]::IsPathRooted($OutFile)) {
    [System.IO.Path]::GetFullPath($OutFile)
} else {
    [System.IO.Path]::GetFullPath((Join-Path (Get-Location) $OutFile))
}
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)
[System.IO.File]::WriteAllLines($target, $lines, $utf8NoBom)

Write-Host "Đã tạo xong $OutFile với các khóa bảo mật ngẫu nhiên (không có BOM UTF-8)."
Write-Host "Bước tiếp theo: chạy 'docker compose up -d --build'"
