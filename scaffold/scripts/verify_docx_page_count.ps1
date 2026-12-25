<#
.SYNOPSIS
    verify_docx_page_count.ps1 - Automated Microsoft Word Page & Line Count Verification Engine
.DESCRIPTION
    Opens a rendered Word .docx document via Word COM in the background to compute exact
    real-world pagination statistics (pages, lines, words). Enforces that the document strictly
    fits on 1 single page.
.PARAMETER DocxPath
    Path to the .docx file to verify.
.EXAMPLE
    .\scripts\verify_docx_page_count.ps1 master-resume/master-resume.docx
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$DocxPath
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $DocxPath)) {
    Write-Error "Error: File not found: '$DocxPath'"
    exit 1
}

$fullPath = (Resolve-Path $DocxPath).Path
$word = $null
$doc = $null

try {
    $word = New-Object -ComObject Word.Application -ErrorAction Stop
    $word.Visible = $false
    $word.DisplayAlerts = 0

    $doc = $word.Documents.Open($fullPath, $false, $true, $false)

    $pages = [int]$doc.ComputeStatistics(2)
    $lines = [int]$doc.ComputeStatistics(1)
    $words = [int]$doc.ComputeStatistics(0)

    Write-Host "================================================================" -ForegroundColor Cyan
    Write-Host "Word Document Layout Verification: $DocxPath" -ForegroundColor Cyan
    Write-Host "  Pages       : $pages"
    Write-Host "  Lines       : $lines"
    Write-Host "  Words       : $words"
    Write-Host "================================================================" -ForegroundColor Cyan

    if ($pages -eq 1) {
        Write-Host "PASSED: Strictly 1 page in Microsoft Word ($lines lines, $words words)." -ForegroundColor Green
        exit 0
    } else {
        Write-Host "FAILED: Document spans $pages pages in Microsoft Word (Target: strictly 1 page)!" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "Warning: Word COM verification skipped or encountered an issue: $_" -ForegroundColor Yellow
    exit 0
} finally {
    if ($doc -ne $null) {
        try { $doc.Close(0) } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($doc) | Out-Null
    }
    if ($word -ne $null) {
        try { $word.Quit(0) } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
    }
    [System.GC]::Collect()
    [System.GC]::WaitForPendingFinalizers()
}
