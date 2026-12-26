#.\prepare-nist.ps1 -Directory C:\test\output\per -SECURITY_TEST

param(
    [Parameter(Mandatory = $true)]
    [string]$Directory,
    [switch]$SECURITY_TEST
)

$HeaderSize = 193
$SequenceSize = 125000

if (-not (Test-Path -LiteralPath $Directory -PathType Container)) {
    Write-Warning "Directory not found: $Directory"
    exit 1
}

if ($SECURITY_TEST) {
    $files = @(Get-ChildItem -LiteralPath $Directory -File | Where-Object { $_.Name -match '^\d{8}-\d{6}-?\.jpg\.enc$' } | Sort-Object Name)
}
else {
    $files = @(Get-ChildItem -LiteralPath $Directory -Filter "*.enc" -File | Sort-Object Name)
}

if ($files.Count -eq 0) {
    Write-Warning "No encrypted files found."
    exit 1
}

$binfile = Join-Path $Directory "nist.bin"
$output = [System.IO.File]::Create($binfile)

try {
    foreach ($file in $files) {
        if ($file.Length -le $HeaderSize) {
            Write-Warning "Skipped invalid file: $($file.Name)"
            continue
        }

        $inputFile = [System.IO.File]::OpenRead($file.FullName)

        try {
            $inputFile.Position = $HeaderSize
            $inputFile.CopyTo($output)

            Write-Host "$($file.Name) : $($file.Length - $HeaderSize) bytes"
        }
        finally {
            $inputFile.Dispose()
        }
    }
}
finally {
    $output.Dispose()
}

$total = (Get-Item -LiteralPath $binfile).Length
$sequences = [Math]::Floor($total / $SequenceSize)

Write-Host ""
Write-Host "--------------------------------------------"
Write-Host "Security test   : $($SECURITY_TEST.IsPresent)"
Write-Host "Files found     : $($files.Count)"
Write-Host "Binary file     : $binfile"
Write-Host "Payload size    : $total bytes"
Write-Host "Sequence length : 1,000,000 bits"
Write-Host "Sequences       : $sequences"
Write-Host "Unused bytes    : $($total % $SequenceSize)"
Write-Host "Required        : 100 sequences"
Write-Host "--------------------------------------------"

if ($sequences -ge 100) {
    Write-Host "READY FOR NIST TESTING" -ForegroundColor Green
}
else {
    Write-Warning "More ciphertext required: $(12500000 - $total) bytes"
}