$word = $null
$doc = $null
try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $word.DisplayAlerts = 0
    $input = 'C:\Users\ppljc\omstu-works-5\Настройка и отладка программно-аппаратных комплексов\ЛР3\ЛР3_А4_Усилитель_Шмидт_ИВТ-244_исправленный.docx'
    $output = 'C:\Users\ppljc\omstu-works-5\Настройка и отладка программно-аппаратных комплексов\ЛР3\report_check\ЛР3_А4_Усилитель_Шмидт_ИВТ-244.pdf'
    $doc = $word.Documents.Open($input, $false, $true)
    $doc.ExportAsFixedFormat($output, 17)
    Write-Output "PDF exported"
}
finally {
    if ($doc -ne $null) { $doc.Close($false) }
    if ($word -ne $null) { $word.Quit() }
}
