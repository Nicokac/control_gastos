# =============================================================================
# Muestra cuantas personas usan la app en produccion (solo lectura)
# Uso: .\scripts\usage_report.ps1 [--days 30] [--launch 2026-11-13]
# =============================================================================

if (-not $env:DB_HOST -or -not $env:DB_NAME -or -not $env:DB_USER -or -not $env:DB_PASSWORD) {
    Write-Host "[ERROR] Variables de entorno de DB no configuradas" -ForegroundColor Red
    Write-Host "Cargar en esta terminal DB_HOST, DB_NAME, DB_USER y DB_PASSWORD."
    Write-Host "Estan en Render -> control-gastos-db -> Connect -> External."
    exit 1
}

python -c "import psycopg2" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Falta el driver de PostgreSQL: pip install psycopg2-binary" -ForegroundColor Red
    exit 1
}

$previousSettings = $env:DJANGO_SETTINGS_MODULE
$previousOptions = $env:PGOPTIONS
$env:DJANGO_SETTINGS_MODULE = "config.settings.prod"
# PostgreSQL rechaza cualquier escritura en esta conexion.
$env:PGOPTIONS = "-c default_transaction_read_only=on"

try {
    python manage.py usage_report @args
    $code = $LASTEXITCODE
} finally {
    $env:DJANGO_SETTINGS_MODULE = $previousSettings
    $env:PGOPTIONS = $previousOptions
}
exit $code
