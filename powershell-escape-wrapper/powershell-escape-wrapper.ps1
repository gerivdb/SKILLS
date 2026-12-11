# powershell-escape-wrapper.ps1 — Couche d'échappement centrale PowerShell (ENV2/CDP)
# Écrit la commande dans un .ps1 intermédiaire, l'exécute avec -WindowStyle Hidden
# pour éviter les fenêtres console visibles et les problèmes d'échappement de shell.
#
# Usage :
#   powershell -ExecutionPolicy Bypass -File powershell-escape-wrapper.ps1 "<commande>"
#   cmd /c "powershell -ExecutionPolicy Bypass -File powershell-escape-wrapper.ps1 '<commande>'"
#
# Sortie JSON sur stdout : { ExitCode, StdOut, StdErr, Success, TimestampUtc }

param(
    [Parameter(Position = 0, Mandatory = $true)]
    [string]$Command
)

$tempDir = [System.IO.Path]::GetTempPath()
$tempScript = Join-Path $tempDir ("kilo_ps_escape_" + [guid]::NewGuid().ToString("N") + ".ps1")

try {
    # Écrire la commande dans un fichier .ps1 temporaire
    Set-Content -LiteralPath $tempScript -Value $Command -Encoding UTF8 -Force

    # Exécuter via powershell avec -WindowStyle Hidden (pas de fenêtre console)
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = "powershell.exe"
    $psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$tempScript`""
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $psi

    if (-not $process.Start()) {
        $result = [PSCustomObject]@{
            ExitCode     = -1
            StdOut       = ""
            StdErr       = "Impossible de démarrer powershell.exe"
            Success      = $false
            TimestampUtc = (Get-Date).ToUniversalTime().ToString("o")
        }
        $result | ConvertTo-Json -Depth 3
        exit -1
    }

    $stdOutRaw = $process.StandardOutput.ReadToEnd()
    $stdErrRaw = $process.StandardError.ReadToEnd()

    $process.WaitForExit(30000) | Out-Null
    $exitCode = $process.ExitCode
    $process.Dispose()

    $result = [PSCustomObject]@{
        ExitCode     = $exitCode
        StdOut       = $stdOutRaw.Trim()
        StdErr       = $stdErrRaw.Trim()
        Success      = ($exitCode -eq 0)
        TimestampUtc = (Get-Date).ToUniversalTime().ToString("o")
    }

    $result | ConvertTo-Json -Depth 3
    exit $exitCode
}
finally {
    if (Test-Path -LiteralPath $tempScript) {
        Remove-Item -LiteralPath $tempScript -Force
    }
}
