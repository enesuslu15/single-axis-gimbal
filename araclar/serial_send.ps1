# Karta bir komut satırı gönderir ve cevabı belirli süre okur.
# Kullanım:  .\araclar\serial_send.ps1 -Cmd "f15" -Seconds 3
#            .\araclar\serial_send.ps1 -Cmd "r10" -StopAfterMs 300   (300 ms sonra "s" gönderip durdurur)
param([Parameter(Mandatory)][string]$Cmd, [string]$Port = "", [int]$Baud = 115200, [double]$Seconds = 3,
      [int]$StopAfterMs = 0)

if (-not $Port) {
    $dev = Get-PnpDevice -Class Ports -PresentOnly | Where-Object { $_.FriendlyName -match "CP210|Silicon Labs|Prolific|CH340|FTDI|USB Serial" } | Select-Object -First 1
    if (-not $dev) { Write-Error "USB-TTL adaptor bulunamadi."; exit 1 }
    $Port = [regex]::Match($dev.FriendlyName, "COM\d+").Value
}
$sp = New-Object System.IO.Ports.SerialPort $Port, $Baud, ([System.IO.Ports.Parity]::None), 8, ([System.IO.Ports.StopBits]::One)
$sp.ReadTimeout = 200
$sp.Open()
try {
    $sp.DiscardInBuffer()
    # Önce boş satır: kartın tamponunda yarım kalmış bir satır varsa temizlenir (ör. "g" + "go" = "ggo")
    $sp.Write("`r`n$Cmd`r`n")
    if ($StopAfterMs -gt 0) {
        $sw = [System.Diagnostics.Stopwatch]::StartNew()
        while ($sw.ElapsedMilliseconds -lt $StopAfterMs) { }   # Start-Sleep'ten daha hassas
        $sp.Write("s`r`n")
    }
    $t0 = Get-Date
    $buf = ""
    while (((Get-Date) - $t0).TotalSeconds -lt $Seconds) {
        $buf += $sp.ReadExisting()
        Start-Sleep -Milliseconds 50
    }
    # Satır satır pipeline'a ver (Select-String ile süzülebilsin)
    $buf -split "`r?`n" | Where-Object { $_ -ne "" }
} finally { $sp.Close() }
