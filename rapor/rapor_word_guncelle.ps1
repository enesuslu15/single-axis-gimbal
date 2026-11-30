# Raporu Word ile açar, içindekiler / şekil / tablo listelerini ve sayfa numaralarını günceller, kaydeder ve PDF üretir.
# Kullanım:  python rapor\rapor_olustur.py ; .\rapor\rapor_word_guncelle.ps1
param([string]$Docx = "$PSScriptRoot\Gimbal_Proje_Raporu.docx")

$Docx = (Resolve-Path $Docx).Path
$pdf = [IO.Path]::ChangeExtension($Docx, ".pdf")
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $d = $word.Documents.Open($Docx)
    $d.Fields.Update() | Out-Null
    foreach ($t in $d.TablesOfContents) { $t.Update() | Out-Null }
    $d.Repaginate()
    foreach ($t in $d.TablesOfContents) { $t.UpdatePageNumbers() | Out-Null }
    foreach ($s in $d.Sections) { foreach ($f in $s.Footers) { $f.Range.Fields.Update() | Out-Null } }
    $d.Save()
    $d.ExportAsFixedFormat($pdf, 17)   # 17 = PDF
    "Sayfa sayisi: " + $d.ComputeStatistics(2)
    $d.Close(0)
    "Guncellendi: $Docx"
    "PDF: $pdf"
} finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
