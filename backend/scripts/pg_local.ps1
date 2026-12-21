param(
    [ValidateSet("start", "stop", "status")]
    [string]$Action = "start"
)

$PgBin = "C:\Program Files\PostgreSQL\19\bin"
$RootDir = (Resolve-Path "$PSScriptRoot\..\..").Path
$DataDir = Join-Path $RootDir ".pgdata"
$LogFile = Join-Path $DataDir "postgres.log"
$ConfFile = Join-Path $DataDir "postgresql.conf"
$PidFile = Join-Path $DataDir "postmaster.pid"
$Port = 5433

if ($Action -eq "start") {
    if (-not (Test-Path $DataDir)) {
        & "$PgBin\initdb.exe" -D $DataDir -U postgres -A trust -E UTF8 --locale=C
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }
    if (Test-Path $ConfFile) {
        $confContent = Get-Content $ConfFile -Raw
        if ($confContent -notmatch "(?m)^unix_socket_directories\s*=") {
            Add-Content -Path $ConfFile -Value "`nunix_socket_directories = ''`nlisten_addresses = '127.0.0.1'`nport = $Port`n"
        }
    }
    if (Test-Path $PidFile) {
        $pidLine = (Get-Content $PidFile -TotalCount 1)
        if ($pidLine -match "^\d+$") {
            $proc = Get-Process -Id ([int]$pidLine) -ErrorAction SilentlyContinue
            if (-not $proc -or $proc.ProcessName -notmatch "postgres") {
                Remove-Item $PidFile -Force -ErrorAction SilentlyContinue
            }
        }
    }

    & "$PgBin\pg_ctl.exe" -D $DataDir status 2>&1 | Out-Null
    if ($LASTEXITCODE -ne 0) {
        & "$PgBin\pg_ctl.exe" -D $DataDir -l $LogFile -o "-p $Port" start
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    } else {
        Write-Host "Local PostgreSQL cluster already running on port $Port."
    }

    $dbExists = & "$PgBin\psql.exe" -h 127.0.0.1 -p $Port -U postgres -tAc "SELECT 1 FROM pg_database WHERE datname='smart_farmer_connect'"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if ($dbExists -ne "1") {
        & "$PgBin\createdb.exe" -h 127.0.0.1 -p $Port -U postgres smart_farmer_connect
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }

    $testDbExists = & "$PgBin\psql.exe" -h 127.0.0.1 -p $Port -U postgres -tAc "SELECT 1 FROM pg_database WHERE datname='smart_farmer_connect_test'"
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if ($testDbExists -ne "1") {
        & "$PgBin\createdb.exe" -h 127.0.0.1 -p $Port -U postgres smart_farmer_connect_test
        if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    }

    Write-Host "PostgreSQL ready on 127.0.0.1:$Port (smart_farmer_connect & smart_farmer_connect_test)."
}
elseif ($Action -eq "stop") {
    & "$PgBin\pg_ctl.exe" -D $DataDir stop
    exit $LASTEXITCODE
}
elseif ($Action -eq "status") {
    & "$PgBin\pg_ctl.exe" -D $DataDir status
    exit $LASTEXITCODE
}
