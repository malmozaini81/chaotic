param(
    [Parameter(Mandatory = $true)]
    [string]$Directory
)

Get-ChildItem -LiteralPath $Directory -File |
Where-Object { $_.Name -match '^\d{8}-\d{6}-?\.jpg\.enc$' } |
Sort-Object Name |
ForEach-Object {
    $base = $_.FullName -replace '\.jpg\.enc$', ''

    $p1 = "${base}.jpg"
    $c1 = "${base}.jpg.enc"
    $p2 = "${base}1.jpg"
    $c2 = "${base}1.jpg.enc"

    Write-Host "`n=================================================="
    Write-Host $_.Name
    Write-Host "=================================================="

    Write-Host "`n=== Known-Plaintext Attack (KPA) ==="

    if ((Test-Path -LiteralPath $p1) -and
        (Test-Path -LiteralPath $p2) -and
        (Test-Path -LiteralPath $c2)) {

        python "$PSScriptRoot\kpa.py" --p1 "$p1" --c1 "$c1" --p2 "$p2" --c2 "$c2"
    } else {
        Write-Host "KPA skipped: required files unavailable"
    }

    Write-Host "`n=== Chosen-Plaintext Attack (CPA) ==="

    $images = [ordered]@{
        b = "Black"
        w = "White"
        o = "One-white"
    }

    foreach ($suffix in $images.Keys) {
        $plain = "${base}${suffix}.jpg"
        $cipher = "${base}${suffix}.jpg.enc"

        Write-Host "`nChosen plaintext: $($images[$suffix])"

        if ((Test-Path -LiteralPath $plain) -and
            (Test-Path -LiteralPath $cipher) -and
            (Test-Path -LiteralPath $p1)) {

            python "$PSScriptRoot\kpa.py" --p1 "$plain" --c1 "$cipher" --p2 "$p1" --c2 "$c1"
        } else {
            Write-Host "CPA skipped: required files unavailable"
        }
    }
}