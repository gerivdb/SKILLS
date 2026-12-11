# powershell-escape-wrapper.psm1 — Couche d'échappement centrale PowerShell (ENV2/CDP)
# Fournit Invoke-CdpPowerShell : exécution de commandes PowerShell via CDP-compatible wrapper
# avec CREATE_NO_WINDOW + -EncodedCommand pour éviter les problèmes d'échappement et les fenêtres visibles.

using namespace System.Diagnostics

function Invoke-CdpPowerShell {
    <#
    .SYNOPSIS
        Exécute une commande PowerShell de manière invisible (CREATE_NO_WINDOW) via -EncodedCommand,
        pour éviter les problèmes d'échappement de shell et les popups console.
    .DESCRIPTION
        Couche centrale d'échappement PowerShell pour ENV2. Toutes les exécutions de commandes
        PowerShell dans l'écosystème doivent passer par ce wrapper pour garantir :
        - Aucune fenêtre console visible (CREATE_NO_WINDOW + -WindowStyle Hidden)
        - Pas d'échappement shell fragile (base64 encodage de la commande)
        - Code de sortie propagé correctement
        - Compatible avec l'exécution via CDP / processus résidents
    .PARAMETER Command
        Chaîne de commande PowerShell à exécuter.
    .PARAMETER TimeoutSeconds
        Délai d'attente en secondes (défaut : 30).
    .PARAMETER NoWindow
        Si présent, force CREATE_NO_WINDOW (défaut : activé).
    .OUTPUTS
        Objet PSCustomObject avec : ExitCode, StdOut, StdErr, Success, TimestampUtc.
    #>
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string]$Command,

        [int]$TimeoutSeconds = 30,

        [switch]$NoWindow = $true
    )

    $encoded = [Convert]::ToBase64String([System.Text.Encoding]::Unicode.GetBytes($Command))

    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = "powershell.exe"
    $psi.Arguments = "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -EncodedCommand $encoded"
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true

    if ($PSBoundParameters.ContainsKey('NoWindow')) {
        $psi.CreateNoWindow = $true
    }

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $psi

    $stdoutBuilder = New-Object System.Text.StringBuilder
    $stderrBuilder = New-Object System.Text.StringBuilder

    $process.OutputDataReceived += { $stdoutBuilder.AppendLine($_.Data) | Out-Null }
    $process.ErrorDataReceived += { $stderrBuilder.AppendLine($_.Data) | Out-Null }

    $started = $process.Start()
    $process.BeginOutputReadLine()
    $process.BeginErrorReadLine()

    $waitResult = $process.WaitForExit($TimeoutSeconds * 1000)

    if (-not $waitResult) {
        try { $process.Kill() } catch {}
        return [PSCustomObject]@{
            ExitCode      = -1
            StdOut        = $stdoutBuilder.ToString().Trim()
            StdErr        = "Timeout après $TimeoutSeconds secondes" + $stderrBuilder.ToString().Trim()
            Success       = $false
            TimestampUtc  = (Get-Date -UtcNow).ToString("o")
        }
    }

    $exitCode = $process.ExitCode
    $process.Dispose()

    return [PSCustomObject]@{
        ExitCode     = $exitCode
        StdOut       = $stdoutBuilder.ToString().Trim()
        StdErr       = $stderrBuilder.ToString().Trim()
        Success      = ($exitCode -eq 0)
        TimestampUtc = (Get-Date -UtcNow).ToString("o")
    }
}

function Test-CdpPowerShellWrapper {
    <#
    .SYNOPSIS
        Test de validation du wrapper d'échappement PowerShell.
    #>
    $result = Invoke-CdpPowerShell -Command "Get-Date -Format o"
    if ($result.Success) {
        Write-Output ("WRAPPER_OK " + $result.StdOut)
        return $true
    } else {
        Write-Error ("WRAPPER_FAIL " + $result.StdErr)
        return $false
    }
}

Export-ModuleMember -Function Invoke-CdpPowerShell, Test-CdpPowerShellWrapper
