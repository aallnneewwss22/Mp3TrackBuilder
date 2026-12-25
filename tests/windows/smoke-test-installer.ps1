$ErrorActionPreference = "Stop"

$installer = Join-Path $PSScriptRoot "..\..\Output\Mp3TrackBuilder-installer.exe"
$installDir = Join-Path $env:RUNNER_TEMP "Mp3TrackBuilder-installer-smoke-test"
$executable = Join-Path $installDir "Mp3TrackBuilder.exe"
$uninstaller = Join-Path $installDir "unins000.exe"
$uninstallLog = Join-Path $env:RUNNER_TEMP "Mp3TrackBuilder-uninstall.log"

function Get-InstalledAppProcesses {
    @(Get-CimInstance -ClassName Win32_Process -Filter "Name = 'Mp3TrackBuilder.exe'" |
        Where-Object {
            $_.ExecutablePath -and
            $_.ExecutablePath.Equals($executable, [StringComparison]::OrdinalIgnoreCase)
        })
}

function Stop-InstalledAppProcesses {
    $deadline = (Get-Date).AddSeconds(20)
    do {
        $processes = Get-InstalledAppProcesses
        foreach ($process in $processes) {
            Write-Host "Stopping Mp3TrackBuilder process $($process.ProcessId) from $($process.ExecutablePath)"
            Stop-Process -Id $process.ProcessId -Force -ErrorAction SilentlyContinue
        }
        if (@(Get-InstalledAppProcesses).Count -eq 0) { return }
        Start-Sleep -Seconds 1
    } while ((Get-Date) -lt $deadline)

    $remaining = Get-InstalledAppProcesses |
        ForEach-Object { "PID=$($_.ProcessId), path=$($_.ExecutablePath)" }
    throw "Mp3TrackBuilder process(es) did not stop: $($remaining -join '; ')"
}

if (!(Test-Path $installer)) { throw "Installer not found: $installer" }
if (Test-Path $installDir) { Remove-Item -LiteralPath $installDir -Recurse -Force }
if (Test-Path $uninstallLog) { Remove-Item -LiteralPath $uninstallLog -Force }

try {
    Write-Host "Installing Mp3TrackBuilder into $installDir"
    $installArgs = @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/SP-", "/DIR=$installDir")
    $installProcess = Start-Process -FilePath $installer -ArgumentList $installArgs -Wait -PassThru
    if ($installProcess.ExitCode -ne 0) { throw "Installer exited with code $($installProcess.ExitCode)." }

    if (!(Test-Path $executable)) { throw "Installed executable not found: $executable" }
    if (!(Test-Path $uninstaller)) { throw "Inno Setup uninstaller not found: $uninstaller" }

    Write-Host "Starting the installed application"
    $appProcess = Start-Process -FilePath $executable -PassThru
    Start-Sleep -Seconds 8
    $appProcess.Refresh()
    if ($appProcess.HasExited) { throw "Mp3TrackBuilder exited during startup with code $($appProcess.ExitCode)." }
    Write-Host "Application remained running after startup."
}
finally {
    if (Test-Path $uninstaller) {
        Write-Host "Stopping all Mp3TrackBuilder processes launched from the test installation"
        Stop-InstalledAppProcesses

        Write-Host "Uninstalling Mp3TrackBuilder; diagnostic log: $uninstallLog"
        $uninstallArgs = @("/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/LOG=$uninstallLog")
        $uninstallProcess = Start-Process -FilePath $uninstaller -ArgumentList $uninstallArgs -Wait -PassThru
        if ($uninstallProcess.ExitCode -ne 0) {
            $logTail = if (Test-Path $uninstallLog) {
                (Get-Content -LiteralPath $uninstallLog -Tail 40) -join [Environment]::NewLine
            } else { "Uninstaller log was not created." }
            throw "Uninstaller exited with code $($uninstallProcess.ExitCode).$([Environment]::NewLine)$logTail"
        }

        # Inno Setup may return from its launcher before the second-phase
        # uninstaller has finished deleting the installed files.
        $deadline = (Get-Date).AddSeconds(60)
        while ((Test-Path $executable) -or (Test-Path $uninstaller)) {
            if ((Get-Date) -ge $deadline) {
                $processDetails = Get-InstalledAppProcesses |
                    ForEach-Object { "PID=$($_.ProcessId), path=$($_.ExecutablePath)" }
                $logTail = if (Test-Path $uninstallLog) {
                    (Get-Content -LiteralPath $uninstallLog -Tail 60) -join [Environment]::NewLine
                } else { "Uninstaller log was not created." }
                throw "Uninstall did not remove all installed executables within 60 seconds. Remaining app processes: $($processDetails -join '; ').$([Environment]::NewLine)Uninstaller log:$([Environment]::NewLine)$logTail"
            }
            Start-Sleep -Seconds 1
        }
    }

    if (Test-Path $installDir) { Remove-Item -LiteralPath $installDir -Recurse -Force }
    if (Test-Path $installDir) { throw "Installation directory still exists after uninstall: $installDir" }
}

Write-Host "Installer smoke test passed: install, launch, process shutdown, and uninstall."
