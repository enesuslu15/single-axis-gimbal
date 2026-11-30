# STM32F103 UART bootloader ile yükleme (CP2102, BOOT0=1)
# Kullanım:  .\araclar\flash_uart.ps1            (COM portu otomatik bulur)
#            .\araclar\flash_uart.ps1 -Port COM8
param(
    [string]$Port = "",
    [string]$Elf  = "$PSScriptRoot\..\Gimbal_FW\Debug\Gimbal_FW.elf"
)

$cli = "D:\STM32CubeIDE_2.1.1\STM32CubeIDE\plugins\com.st.stm32cube.ide.mcu.externaltools.cubeprogrammer.win32_2.2.400.202601091506\tools\bin\STM32_Programmer_CLI.exe"

if (-not $Port) {
    $dev = Get-PnpDevice -Class Ports -PresentOnly | Where-Object { $_.FriendlyName -match "CP210|Silicon Labs|Prolific|CH340|FTDI|USB Serial" } | Select-Object -First 1
    if (-not $dev) { Write-Error "USB-TTL adaptor bulunamadi. USB'ye takili mi, surucu kurulu mu?"; exit 1 }
    $Port = [regex]::Match($dev.FriendlyName, "COM\d+").Value
}
$Elf = (Resolve-Path $Elf).Path
Write-Host "Port: $Port   Dosya: $Elf"

# -c : baglan (8E1 = bootloader'in istedigi cift parite)
# -w : yaz (gereken sayfalari kendisi siler),  -v : dogrula,  -s : yazdiktan sonra programi calistir
# Not: "-e all" (tam silme) bu kartta takiliyor, kullanma.
# (-s sayesinde BOOT0=1 iken de program calisir; reset atinca yine bootloader'a doner)
& $cli -c port=$Port br=115200 P=EVEN db=8 sb=1 -w "$Elf" -v -s
exit $LASTEXITCODE
