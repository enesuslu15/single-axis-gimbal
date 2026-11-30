# Seri porttan okuma (115200 8N1). Ctrl+C ile cikilir.
# Kullanım:  .\araclar\serial_read.ps1            (CP2102'yi otomatik bulur)
#            .\araclar\serial_read.ps1 -Port COM8 -Seconds 10
param([string]$Port = "", [int]$Baud = 115200, [int]$Seconds = 0)

if (-not $Port) {
    $dev = Get-PnpDevice -Class Ports -PresentOnly | Where-Object { $_.FriendlyName -match "CP210|Silicon Labs|Prolific|CH340|FTDI|USB Serial" } | Select-Object -First 1
    if (-not $dev) { Write-Error "USB-TTL adaptor bulunamadi."; exit 1 }
    $Port = [regex]::Match($dev.FriendlyName, "COM\d+").Value
}
$sp = New-Object System.IO.Ports.SerialPort $Port, $Baud, ([System.IO.Ports.Parity]::None), 8, ([System.IO.Ports.StopBits]::One)
$sp.ReadTimeout = 200
$sp.Open()
Write-Host "$Port acildi ($Baud 8N1). Okunuyor..."
$t0 = Get-Date
$kalan = ""
try {
    while ($Seconds -eq 0 -or ((Get-Date) - $t0).TotalSeconds -lt $Seconds) {
        $kalan += $sp.ReadExisting()
        # Tamamlanmış satırları pipeline'a ver (Select-String ile süzülebilsin)
        $parcalar = $kalan -split "`r?`n"
        $kalan = $parcalar[-1]
        $parcalar[0..($parcalar.Count - 2)] | Where-Object { $_ -ne "" }
        Start-Sleep -Milliseconds 50
    }
    if ($kalan) { $kalan }
} finally { $sp.Close() }
