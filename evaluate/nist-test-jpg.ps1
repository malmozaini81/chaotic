# NIST SP 800-22 Statistical Test Suite (STS v2.1.2)
# Input: Encrypted JPEG payload (excluding 193-byte metadata)
# Input format: Binary
# Sequence length: 1,000,000 bits
# Statistical tests: All 15 tests with default parameters

$path = (Read-Host "Enter encrypted JPEG file path").Trim('"')

if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
    Write-Warning "File not found: $path"
    exit 1
}

$data = [System.IO.File]::ReadAllBytes($path)
$offset = 193
$payloadSize = $data.Length - $offset

$sequences = [Math]::Floor($payloadSize * 8 / 1000000)

if ($sequences -lt 1) {
    Write-Warning "Insufficient data for NIST testing."
    exit 1
}

$binfile = [System.IO.Path]::ChangeExtension($path, ".bin")
[System.IO.File]::WriteAllBytes($binfile, $data[$offset..($data.Length - 1)])

$generator = "0"
$Tests = "1"
$Parameters = "0"
$inputFormat = "1"

Write-Host ""
Write-Host "           N I S T    T E S T    I N F O R M A T I O N"
Write-Host "           ____________________________________________"
Write-Host ""
Write-Host "    Input file       : $path"
Write-Host "    Binary file      : $binfile"
Write-Host "    File size        : $($data.Length) bytes"
Write-Host "    Header offset    : $offset bytes"
Write-Host "    Payload size     : $payloadSize bytes"
Write-Host "    Sequence length  : 1,000,000 bits"
Write-Host "    Bitstreams       : $sequences"
Write-Host "    Unused bytes     : $($payloadSize % 125000)"
Write-Host "    NIST version     : STS 2.1.2"
Write-Host "    Input format     : Binary"
Write-Host "    Statistical tests: All 15 tests"
Write-Host "    Test parameters  : Default (no adjustments)"
Write-Host "           ____________________________________________"
Write-Host ""

if ($sequences -lt 100) {
    Write-Warning "Fewer than 100 sequences. Results are preliminary."
}

@($generator, $binfile, $Tests, $Parameters, "$sequences", $inputFormat) | .\assess.exe 1000000

# NIST STS v2.1.2 returns 1 upon successful completion.
if ($LASTEXITCODE -ne 1) {
    Write-Warning "Unexpected NIST exit code: $LASTEXITCODE"
    exit 1
}

$report = ".\experiments\AlgorithmTesting\finalAnalysisReport.txt"
$reportfile = [System.IO.Path]::ChangeExtension($path, ".nist.txt")

Copy-Item -LiteralPath $report -Destination $reportfile -Force
Write-Host "Report saved: $reportfile"

# Analyze NIST results.
$rows = @(
    Get-Content -LiteralPath $reportfile | ForEach-Object {
        if ($_ -match '^\s*(?:\d+\s+){10}([\d.]+|----)\s*(\*?)\s+(\d+)/(\d+)\s*(\*?)\s+(\S+)') {
            [PSCustomObject]@{
                Test = $Matches[6]
                PValue = $(if ($Matches[1] -eq "----") { $null } else { [double]$Matches[1] })
                Passed = [int]$Matches[3]
                Total = [int]$Matches[4]
                UniformityFailed = ($Matches[2] -eq "*")
                ProportionFailed = ($Matches[5] -eq "*")
            }
        }
    }
)

$propFails = @($rows | Where-Object { $_.ProportionFailed })
$unifFails = @($rows | Where-Object { $_.UniformityFailed })
$unifLow = @($rows | Where-Object { $_.PValue -ge 0.0001 -and $_.PValue -lt 0.01 })
$failed = @($rows | Where-Object { $_.ProportionFailed -or $_.UniformityFailed })
$minP = ($rows | Measure-Object PValue -Minimum).Minimum
$maxP = ($rows | Measure-Object PValue -Maximum).Maximum
