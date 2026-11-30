# Gimbal_FW projesini CubeIDE'nin komut satırı derleyicisiyle derler.
# Kullanım:  .\araclar\derle.ps1            (değişen dosyaları derler)
#            .\araclar\derle.ps1 -Temiz     (her şeyi baştan derler)
#            .\araclar\derle.ps1 -KodUret   (önce .ioc'tan CubeMX ile kod üretir, sonra derler)
param([switch]$Temiz, [switch]$KodUret)

$ide  = "D:\STM32CubeIDE_2.1.1\STM32CubeIDE\stm32cubeidec.exe"
$mx   = "D:\STM32CubeIDE_2.1.1\MX\STM32CubeMX.exe"
$proj = (Resolve-Path "$PSScriptRoot\..\Gimbal_FW").Path
# Eclipse çalışma alanı proje klasörünü kirletmesin diye dışarıda tutuluyor
$ws   = Join-Path $env:LOCALAPPDATA "GimbalDerlemeAlani"

if ($KodUret) {
    $script = Join-Path $env:TEMP "gimbal_cubemx.txt"
    # CubeMX script'i BOM'suz UTF-8 olmalı (bkz. rapor/Zorluklar_ve_Hatalar.md madde 5)
    [IO.File]::WriteAllText($script, "config load `"$proj\Gimbal_FW.ioc`"`nproject generate`nexit`n", (New-Object System.Text.UTF8Encoding $false))
    $log = Join-Path $env:TEMP "gimbal_cubemx_log.txt"
    Start-Process $mx -ArgumentList "-q", $script -NoNewWindow -Wait -RedirectStandardOutput $log
    $sonuc = Get-Content $log -Encoding utf8 | Select-String "^OK|^KO"
    Write-Host "CubeMX kod uretimi: $($sonuc -join ' ')"
}

$hedef = if ($Temiz) { "-cleanBuild" } else { "-build" }
& $ide --launcher.suppressErrors -nosplash -application org.eclipse.cdt.managedbuilder.core.headlessbuild `
    -data $ws -import $proj $hedef "Gimbal_FW/Debug" |
    Select-String "error|warning:|Build Finished|^\s+\d+\s+\d+\s+\d+" | ForEach-Object { $_.Line }
