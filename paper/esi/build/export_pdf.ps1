# Export a Word file to PDF with Microsoft Word, without changing it and without touching other documents.
#   powershell -File export_pdf.ps1 -Docx <file.docx> -Pdf <file.pdf>
param([Parameter(Mandatory = $true)][string]$Docx, [Parameter(Mandatory = $true)][string]$Pdf)
$ErrorActionPreference = 'Stop'
# A PowerShell 7 parent may supply a module path without the Windows PowerShell utilities.
Import-Module -Name "$PSHOME\Modules\Microsoft.PowerShell.Utility\Microsoft.PowerShell.Utility.psd1"
$source = [System.IO.Path]::GetFullPath($Docx)
$target = [System.IO.Path]::GetFullPath($Pdf)
if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "There is no $source" }
$before = (Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash
$running = @(Get-Process WINWORD -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
$word = New-Object -ComObject Word.Application
# Only a Word that this script has started is closed at the end; one that was already open is left as it is
$started = @(Get-Process WINWORD -ErrorAction SilentlyContinue | Where-Object { $running -notcontains $_.Id }).Count -gt 0
$document = $null
try {
    if ($word.Documents.Count -ne 0) { throw 'Word returned an instance that has documents; nothing was done' }
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $word.AutomationSecurity = 3
    $document = $word.Documents.Open($source, $false, $true, $false)
    $document.Repaginate()
    $pages = $document.ComputeStatistics(2)
    # 17: PDF; 0: print quality; 0: all pages; 0: content only; bookmarks from headings; structure tags; the last value asks for PDF/A, in which Word embeds every font
    $document.ExportAsFixedFormat($target, 17, $false, 0, 0, 1, $pages, 0, $true, $true, 1, $true, $true, $true)
    "$pages pages -> $target"
} finally {
    if ($null -ne $document) { $document.Close(0) }
    if ($started -and $word.Documents.Count -eq 0) { $word.Quit() }
    [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word)
}
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $source).Hash -ne $before) { throw 'The Word file changed during the export' }
