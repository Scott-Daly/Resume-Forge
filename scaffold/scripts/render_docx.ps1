<#
.SYNOPSIS
    render_docx.ps1 - Deterministic Pandoc Resume to Word (.docx) Compiler for PowerShell
.DESCRIPTION
    Converts Markdown resumes to ATS-compliant .docx files using Pandoc with optional reference template.
.PARAMETER TargetPath
    Path to the markdown resume to render.
.EXAMPLE
    .\scripts\render_docx.ps1 -TargetPath master-resume/master-resume.md
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$TargetPath
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -Path $TargetPath)) {
    Write-Error "Error: Input file '$TargetPath' not found."
    exit 1
}

if (-not (Get-Command pandoc -ErrorAction SilentlyContinue)) {
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
}
$pandocCmd = Get-Command pandoc -ErrorAction SilentlyContinue
if (-not $pandocCmd) {
    Write-Host "======================================================================" -ForegroundColor Red
    Write-Host "ERROR: 'pandoc' is not installed or not found in system PATH." -ForegroundColor Red
    Write-Host "----------------------------------------------------------------------" -ForegroundColor Yellow
    Write-Host "Pandoc is required to compile Markdown resumes to Word (.docx)."
    Write-Host "To install on Windows:"
    Write-Host "  winget install JohnMacFarlane.Pandoc" -ForegroundColor Cyan
    Write-Host "  or: choco install pandoc" -ForegroundColor Cyan
    Write-Host "======================================================================" -ForegroundColor Red
    exit 1
}

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$WorkspaceRoot = Split-Path -Parent $ScriptDir

function Test-FileIsLocked {
    param([string]$FilePath)
    if (-not (Test-Path -Path $FilePath)) { return $false }
    try {
        $fileStream = [System.IO.File]::Open($FilePath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
        if ($fileStream) { $fileStream.Dispose() }
        return $false
    } catch {
        return $true
    }
}

$ResolvedTarget = (Resolve-Path $TargetPath).Path
$TargetDir = Split-Path -Parent $ResolvedTarget
$CleanBase = [System.IO.Path]::GetFileNameWithoutExtension($ResolvedTarget)
$OutputDocx = Join-Path $TargetDir "$CleanBase.docx"

if (Test-FileIsLocked -FilePath $OutputDocx) {
    Write-Host "==> Warning: '$OutputDocx' is currently open and locked (e.g. in Microsoft Word)." -ForegroundColor Yellow
    $OutputDocx = Join-Path $TargetDir "$CleanBase-v2.docx"
    Write-Host "==> Rendering to active alternative: $OutputDocx" -ForegroundColor Cyan
}

$ReferenceDoc = Join-Path $WorkspaceRoot "templates\resume-reference.docx"
$PandocArgs = @("-f", "markdown", "-t", "docx", "$ResolvedTarget", "-o", "$OutputDocx")

if (Test-Path $ReferenceDoc) {
    Write-Host "==> Applying style template: templates\resume-reference.docx" -ForegroundColor Green
    $PandocArgs += "--reference-doc=$ReferenceDoc"
} else {
    Write-Host "==> Notice: templates\resume-reference.docx not found; using standard Pandoc defaults." -ForegroundColor DarkGray
}

Write-Host "==> Compiling: $TargetPath -> $OutputDocx" -ForegroundColor Cyan
& pandoc @PandocArgs

if ($LASTEXITCODE -eq 0) {
    Write-Host "==> Successfully rendered: $OutputDocx" -ForegroundColor Green

    $verifyScript = Join-Path $ScriptDir "verify_docx_page_count.ps1"
    if (Test-Path $verifyScript) {
        & $verifyScript $OutputDocx
        if ($LASTEXITCODE -ne 0) {
            Write-Error "Gate Failure: Document failed 1-page verification!"
            exit 1
        }
    }
} else {
    Write-Error "Pandoc compilation failed with exit code $LASTEXITCODE"
}
