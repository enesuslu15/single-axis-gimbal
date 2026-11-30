# Zamanlanmış komutlarla test çalıştırır, 100 Hz telemetriyi CSV'ye kaydeder.
#
# Kullanım:
#   .\araclar\kayit.ps1 -Ad "kaskad_basamak10" -Plan "0:ref 10", "3:ref 0" -Sure 6
#
#   -Plan : "saniye:komut" listesi. Kayıt başladıktan o kadar saniye sonra komut gönderilir.
#   -Sure : toplam kayıt süresi (s)
#   Kayıt başında otomatik 't2' (CSV modu), sonunda 't1' gönderilir.
#   Dosya: veri\<YYYYMMDD_HHMMSS>_<Ad>.csv
#   Sütunlar (açı ve hız 0,1 birim): ms,durum,hata,ref,aci,ivme,pot,hiz,wref,u,ie
param(
    [Parameter(Mandatory)][string]$Ad,
    [string[]]$Plan = @(),
    [double]$Sure = 5,
    [string]$Port = ""
)

if (-not $Port) {
    $dev = Get-PnpDevice -Class Ports -PresentOnly | Where-Object { $_.FriendlyName -match "CP210|Silicon Labs|Prolific|CH340|FTDI|USB Serial" } | Select-Object -First 1
    if (-not $dev) { Write-Error "USB-TTL adaptor bulunamadi."; exit 1 }
    $Port = [regex]::Match($dev.FriendlyName, "COM\d+").Value
}

$adimlar = foreach ($p in $Plan) {
    $i = $p.IndexOf(":")
    # Türkçe Windows ondalık virgül üretebilir ("0,20"): [double] bunu 20 okur. Noktaya çevirip kültürden bağımsız oku.
    $sn = [double]::Parse($p.Substring(0, $i).Replace(",", "."), [Globalization.CultureInfo]::InvariantCulture)
    [pscustomobject]@{ T = $sn; Cmd = $p.Substring($i + 1); Gitti = $false }
}

$klasor = Join-Path $PSScriptRoot "..\veri"
New-Item -ItemType Directory -Force $klasor | Out-Null
$dosya = Join-Path (Resolve-Path $klasor) ("{0}_{1}.csv" -f (Get-Date -Format "yyyyMMdd_HHmmss"), $Ad)

$sp = New-Object System.IO.Ports.SerialPort $Port, 115200, ([System.IO.Ports.Parity]::None), 8, ([System.IO.Ports.StopBits]::One)
$sp.Open()
$satirlar = New-Object System.Collections.Generic.List[string]
$mesajlar = New-Object System.Collections.Generic.List[string]
try {
    $sp.DiscardInBuffer()
    $sp.Write("`r`nt2`r`n")      # önce boş satır: kart tamponunda yarım satır kalmasın
    Start-Sleep -Milliseconds 100
    $sw = [System.Diagnostics.Stopwatch]::StartNew()
    $kalan = ""
    while ($sw.Elapsed.TotalSeconds -lt $Sure) {
        foreach ($a in $adimlar) {
            if (-not $a.Gitti -and $sw.Elapsed.TotalSeconds -ge $a.T) {
                $sp.Write("$($a.Cmd)`r`n"); $a.Gitti = $true
                $mesajlar.Add(("{0,6:F2} s  -> {1}" -f $sw.Elapsed.TotalSeconds, $a.Cmd))
            }
        }
        $kalan += $sp.ReadExisting()
        $parca = $kalan -split "`r?`n"
        $kalan = $parca[-1]
        foreach ($s in $parca[0..($parca.Count - 2)]) {
            # Yalnız eksiksiz satırlar (11 alan, hepsi sayı). Gönderme tamponu dolarsa kart bayt atabilir.
            if ($s -match '^D,-?\d+(,-?\d+){10}$') { $satirlar.Add($s.Substring(2)) }
            elseif ($s.StartsWith(">>")) { $mesajlar.Add(("{0,6:F2} s  {1}" -f $sw.Elapsed.TotalSeconds, $s)) }
        }
        Start-Sleep -Milliseconds 5
    }
    $sp.Write("t1`r`n")
} finally { $sp.Close() }

$baslik = "ms,durum,hata,ref,aci,ivme,pot,hiz,wref,u,ie"
[IO.File]::WriteAllLines($dosya, @($baslik) + $satirlar)
$mesajlar | ForEach-Object { $_ }
"Kayit: $dosya  ($($satirlar.Count) satir)"
