param(
    [Parameter(Mandatory=$true)]
    [string]$CanonMarkdownPath,
    [Parameter(Mandatory=$false)]
    [string]$OutputJsonPath = ""
)

$ErrorActionPreference = 'Stop'

# Embedded UTF-8 rule table (read directly as UTF-8 from $PSCommandPath so BOM-less UTF-8 works on both Windows PowerShell 5.1 and PowerShell 7+)
$null = @'
__RULES_JSON_BEGIN__
{
  "detectedBookTitleDefault": "古典仙侠正文",
  "fallbackTitleDefault": "正文草稿",
  "metadataHeadingPattern": "^#{1,6}\\s*(备注|附注|本章备注|本章说明|大纲|设定备注|修改说明|作者注|Metadata|Notes)\\b",
  "chapterHeadingPattern": "^(?:#{1,3}\\s+)?第(\\d+|[零〇一二三四五六七八九十百千两]+)章\\s+(.+)$",
  "specialHeadingPattern": "^(?:#{1,3}\\s+)?(楔子|序章|引子|尾声|番外)(?:\\s+(.+))?$",
  "bookTitleQuotePattern": "《([^》]+)》",
  "outlineOpenBracket": "【",
  "outlineCloseBracket": "】",
  "hardForbiddenTypos": [
    "梗米",
    "青梗"
  ],
  "contextReviewHints": [
    { "Term": "修为总算稳固了几分", "Hint": "总结口号腔提示，破关或盘账宜落回具体经脉体感或账目动作" },
    { "Term": "手弩",               "Hint": "请核对持有者身份（州县普通捕快衙役通常禁配违禁军弩）" },
    { "Term": "洒家",               "Hint": "请核对说话人身份，非特定草莽江湖人物勿滥用水浒腔" },
    { "Term": "打开天窗说亮话",     "Hint": "请核对说话人身份，温和医者或读书人勿说绿林切口" },
    { "Term": "攒下的嚼谷",         "Hint": "日常口粮称嚼谷，存下的钱宜作“攒下的余钱”" },
    { "Term": "抵扣差价",           "Hint": "现代商务词提示；当面买卖找补差额宜直写找零或添补铜钱" },
    { "Term": "颈动脉",             "Hint": "现代解剖词提示，古典语境宜作“脖颈/咽喉”" },
    { "Term": "视觉死角",           "Hint": "现代术语提示，古典语境宜作“眼角盲处”" },
    { "Term": "独立通风",           "Hint": "现代房产词提示，请核对语境" },
    { "Term": "丹田本命真炁",       "Hint": "网游属性复合词提示，宜拆作具体丹道修持节点表达" },
    { "Term": "精血印记",           "Hint": "套话提示，可改用平实白话验物表达" },
    { "Term": "血契牵连",           "Hint": "套话提示，可改用平实白话验物表达" },
    { "Term": "方有问鼎大道之日",   "Hint": "书封口号腔提示，内心戏宜落回眼前具体利害与修持关隘" },
    { "Term": "无利之局不赴",       "Hint": "苟道口号提示，建议删去标签化宣言" },
    { "Term": "必死之险不争",       "Hint": "苟道口号提示，建议删去标签化宣言" }
  ],
  "contextReviewRegexes": [
    {
      "Name": "REALM_LEVEL_SUFFIX",
      "Pattern": "(候气|引气|通脉|筑基|紫府|金丹|元婴|阳神|炼神|合道|周天)境?(初期|前期|中期|后期|大圆满|[一二三四五六七八九十]+层)",
      "Hint": "修行境界勿挂前/中/后期或层数后缀"
    },
    {
      "Name": "SONG_VERNACULAR_SHENGDE",
      "Pattern": "(?:俺|某|洒家)省得(?=[，。！？！”」』]|$)",
      "Hint": "水浒腔“省得=知晓”提示（作“免得”解的“省得+动词”完全正常）"
    }
  ],
  "clicheExpressions": [
    "眼睛一亮", "眼神微冷", "嘴角勾起", "眼中闪过", "倒吸一口凉气",
    "落针可闻", "顷刻间", "粉身碎骨", "庞然大物", "当务之急"
  ],
  "digits": { "零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9 },
  "units":  { "十": 10, "百": 100, "千": 1000 }
}
__RULES_JSON_END__
'@

$selfText = [System.IO.File]::ReadAllText($PSCommandPath, [System.Text.Encoding]::UTF8)
$rulesMatch = [regex]::Match($selfText, '__RULES_JSON_BEGIN__\r?\n([\s\S]*?)\r?\n__RULES_JSON_END__')
if (-not $rulesMatch.Success) {
    throw "Failed to load embedded UTF-8 rules block."
}
$rules = $rulesMatch.Groups[1].Value | ConvertFrom-Json

$raw = [System.IO.File]::ReadAllText($CanonMarkdownPath, [System.Text.Encoding]::UTF8)

# Strip optional UTF-8 BOM, YAML frontmatter at top of file, and HTML comments so metadata/notes are never scanned as prose
$cleaned = $raw.TrimStart([char]0xFEFF)
$cleaned = [regex]::Replace($cleaned, '\A---\r?\n[\s\S]*?\r?\n(?:---|\.\.\.)(?:\r?\n|$)', '')
$cleaned = [regex]::Replace($cleaned, '<!--[\s\S]*?-->', '')

function ConvertFrom-ChineseNumber([string]$s) {
    if ($s -match '^\d+$') { return [int]$s }
    $total = 0
    $current = 0
    foreach ($ch in $s.ToCharArray()) {
        $key = [string]$ch
        $dProp = $rules.digits.PSObject.Properties[$key]
        $uProp = $rules.units.PSObject.Properties[$key]
        if ($null -ne $dProp) {
            $current = [int]$dProp.Value
        } elseif ($null -ne $uProp) {
            $u = [int]$uProp.Value
            if ($current -eq 0) { $current = 1 }
            $total += $current * $u
            $current = 0
        }
    }
    return ($total + $current)
}

$errors = New-Object System.Collections.Generic.List[string]
$notices = New-Object System.Collections.Generic.List[string]

$detectedBookTitle = [string]$rules.detectedBookTitleDefault
$lines = $cleaned -split "`r?`n"
$chapters = @()
$cur = $null
$autoIndex = 0
$inMetadataSection = $false
$fallbackTitle = [string]$rules.fallbackTitleDefault
$orphanParagraphs = New-Object System.Collections.Generic.List[string]

foreach ($line in $lines) {
    $trimmed = $line.Trim()
    if ($trimmed.Length -eq 0) { continue }

    if ($trimmed -match [string]$rules.metadataHeadingPattern) {
        $inMetadataSection = $true
        continue
    }

    if ($trimmed -match [string]$rules.chapterHeadingPattern) {
        if ($null -ne $cur) { $chapters += $cur }
        $inMetadataSection = $false
        $numToken = $Matches[1]
        $shortT = $Matches[2].Trim()
        $cleanFullTitle = ($trimmed -replace '^#{1,3}\s+', '').Trim()
        $chNum = ConvertFrom-ChineseNumber $numToken
        if ($numToken -notmatch '^\d+$') {
            $notices.Add("CHINESE_NUMERAL_HEADING: '$cleanFullTitle' (parsed as Ch $chNum)")
        }
        $autoIndex = $chNum
        $cur = [ordered]@{
            number     = $chNum
            fullTitle  = $cleanFullTitle
            shortTitle = $shortT
            paragraphs = New-Object System.Collections.Generic.List[string]
        }
        continue
    }

    if ($trimmed -match [string]$rules.specialHeadingPattern) {
        if ($null -ne $cur) { $chapters += $cur }
        $inMetadataSection = $false
        $shortT = if ($Matches[2]) { $Matches[2].Trim() } else { $Matches[1].Trim() }
        $cleanFullTitle = ($trimmed -replace '^#{1,3}\s+', '').Trim()
        $autoIndex++
        $cur = [ordered]@{
            number     = $autoIndex
            fullTitle  = $cleanFullTitle
            shortTitle = $shortT
            paragraphs = New-Object System.Collections.Generic.List[string]
        }
        continue
    }

    if ($trimmed -match '^#\s+(.+)$' -and $null -eq $cur) {
        $hdr = $Matches[1].Trim()
        $fallbackTitle = $hdr
        if ($hdr -match [string]$rules.bookTitleQuotePattern) {
            $detectedBookTitle = $Matches[1]
        }
        continue
    }

    if ($inMetadataSection) { continue }

    if ($null -ne $cur) {
        if ($cur.paragraphs.Count -eq 0 -and $trimmed -match '^>\s*') {
            continue
        }
        $cur.paragraphs.Add($trimmed)
    } else {
        if ($trimmed -notmatch '^>\s*' -and $trimmed -notmatch '^(?:---|===|\*\*\*)$') {
            $orphanParagraphs.Add($trimmed)
        }
    }
}
if ($null -ne $cur) { $chapters += $cur }

if ($chapters.Count -eq 0 -and $orphanParagraphs.Count -gt 0) {
    $chapters += [ordered]@{
        number     = 1
        fullTitle  = $fallbackTitle
        shortTitle = $fallbackTitle
        paragraphs = $orphanParagraphs
    }
}

$openB = [string]$rules.outlineOpenBracket
$closeB = [string]$rules.outlineCloseBracket

$exportChapters = @()
foreach ($ch in $chapters) {
    $pHtmlList = New-Object System.Collections.Generic.List[string]

    foreach ($p in $ch.paragraphs) {
        $preview = $p.Substring(0, [Math]::Min(36, $p.Length))

        foreach ($typo in $rules.hardForbiddenTypos) {
            $tStr = [string]$typo
            if ($p.Contains($tStr)) {
                $errors.Add("FORBIDDEN_TYPO in Ch $($ch.number) ('$tStr'): $preview...")
            }
        }

        if ($p.Contains($openB) -or $p.Contains($closeB)) {
            $errors.Add("OUTLINE_BRACKET in Ch $($ch.number): $preview...")
        }

        if ($p -match '```|\*\*|__|^#{1,6}\s+|#{2,}|^(?:(?:\*\s*){3,}|(?:-\s*){3,})$|^[-*+]\s+\S') {
            $errors.Add("MARKDOWN_ARTIFACT in Ch $($ch.number): $preview...")
        }

        if ($p.Length -gt 320) {
            $notices.Add("LONG_PARAGRAPH ($($p.Length) chars > 320) in Ch $($ch.number): $preview...")
        }

        $escaped = [System.Net.WebUtility]::HtmlEncode($p)
        $pHtmlList.Add("<p>$escaped</p>")
    }

    $chFullText = $ch.paragraphs -join "`n"

    foreach ($item in $rules.contextReviewHints) {
        $term = [string]$item.Term
        if ($chFullText.Contains($term)) {
            $notices.Add("CONTEXT_NOTICE in Ch $($ch.number): '$term' - $([string]$item.Hint)")
        }
    }

    foreach ($rule in $rules.contextReviewRegexes) {
        $m = [regex]::Match($chFullText, [string]$rule.Pattern)
        if ($m.Success) {
            $notices.Add("$([string]$rule.Name) in Ch $($ch.number): '$($m.Value)' - $([string]$rule.Hint)")
        }
    }

    foreach ($expr in $rules.clicheExpressions) {
        $eStr = [string]$expr
        $count = ([regex]::Matches($chFullText, [regex]::Escape($eStr))).Count
        if ($count -ge 2) {
            $notices.Add("REPEATED_CLICHE in Ch $($ch.number): '$eStr' appeared $count times")
        }
    }

    $charCount = ($ch.paragraphs -join '').Length
    $exportChapters += [ordered]@{
        number              = $ch.number
        fullTitle           = $ch.fullTitle
        shortTitle          = $ch.shortTitle
        paragraphCount      = $ch.paragraphs.Count
        charCountNoNewlines = $charCount
        charCount           = $charCount
        bodyText            = ($ch.paragraphs -join "`n`n")
        bodyHtml            = ($pHtmlList -join '')
        htmlContent         = ($pHtmlList -join '')
    }
    Write-Output ("Ch {0}: {1} | Paras: {2} | Chars: {3}" -f $ch.number, $ch.fullTitle, $ch.paragraphs.Count, $charCount)
}

if ($notices.Count -gt 0) {
    Write-Output "=== STYLE NOTICES (Non-blocking review hints) ==="
    foreach ($n in $notices) { Write-Output $n }
}

if ($errors.Count -gt 0) {
    Write-Output "=== AUDIT ERRORS (Blocking) ==="
    foreach ($e in $errors) { Write-Output $e }
    exit 1
} else {
    Write-Output "AUDIT_OK: Zero blocking errors, zero markdown leaks, all $($chapters.Count) chapters cleanly segmented."
}

if ($OutputJsonPath -ne "") {
    $payload = [ordered]@{
        bookTitle = $detectedBookTitle
        chapters  = $exportChapters
    }
    $jsonStr = $payload | ConvertTo-Json -Depth 6
    [System.IO.File]::WriteAllText($OutputJsonPath, $jsonStr, (New-Object System.Text.UTF8Encoding($false)))
    Write-Output "Exported HTML-ready JSON to: $OutputJsonPath"
}
exit 0
