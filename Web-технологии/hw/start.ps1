# Быстрый запуск проекта «Гараж»
# Поднимает backend (dotnet run) и frontend (npm run dev) в отдельных окнах,
# затем открывает браузер на http://localhost:5173.
#
# Запуск:  .\start.ps1   (или двойной клик по start.cmd)

$root = $PSScriptRoot

# Если npm не виден (fnm без hook в профиле) — пробуем типовой путь установки fnm
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    $fnmNode = "$env:APPDATA\fnm\node-versions"
    if (Test-Path $fnmNode) {
        $latest = Get-ChildItem $fnmNode | Sort-Object Name -Descending | Select-Object -First 1
        if ($latest) { $env:Path = "$($latest.FullName)\installation;$env:Path" }
    }
}

# --- Проверка окружения ---
foreach ($tool in @("dotnet", "npm")) {
    if (-not (Get-Command $tool -ErrorAction SilentlyContinue)) {
        Write-Host ""
        Write-Host "ОШИБКА: не найден '$tool'." -ForegroundColor Red
        Write-Host "Убедись, что .NET SDK и Node.js установлены и есть в PATH" -ForegroundColor Red
        Write-Host "(при использовании fnm: fnm env --use-on-cd | Out-String | Invoke-Expression)"
        exit 1
    }
}

Write-Host "Запуск backend (ASP.NET Core)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command", "Set-Location '$root\backend\Garage.Api'; dotnet run"
)

Write-Host "Запуск frontend (Vite + React)..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList @(
    "-NoExit",
    "-Command", "Set-Location '$root\frontend'; npm run dev"
)

Write-Host ""
Write-Host "Оба сервера запускаются в отдельных окнах." -ForegroundColor Green
Write-Host "Браузер откроется через несколько секунд: http://localhost:5173"
Write-Host ""
Write-Host "Для остановки: закрой оба окна серверов (или Ctrl+C в каждом)."

Start-Sleep -Seconds 8
Start-Process "http://localhost:5173"
