param(
    [Parameter(Mandatory=$true)]
    [string]$CanonMarkdownPath,
    [Parameter(Mandatory=$false)]
    [string]$OutputJsonPath = ""
)

$ErrorActionPreference = 'Stop'

# Embedded UTF-8 rule table (supports 第(\d+|[零〇一二三四五六七八九十百千两]+)[章話] and Japanese 両; read directly as UTF-8 from $PSCommandPath so BOM-less UTF-8 works on both Windows PowerShell 5.1 and PowerShell 7+)
$null = @'
__RULES_JSON_BEGIN__
{
  "detectedBookTitleDefault": "古典仙侠本文",
  "fallbackTitleDefault": "本文草稿",
  "metadataHeadingPattern": "^#{1,6}\\s*(備考|注記|本話備考|本話説明|プロット|あらすじ|設定メモ|改稿メモ|作者注|Metadata|Notes)\\b",
  "chapterHeadingPattern": "^(?:#{1,3}\\s+)?第(\\d+|[零〇一二三四五六七八九十百千両两]+)([章話])\\s+(.+)$",
  "specialHeadingPattern": "^(?:#{1,3}\\s+)?(プロローグ|序章|幕間|エピローグ|終章|番外編|楔子|引子|尾声|番外)(?:\\s+(.+))?$",
  "bookTitleQuotePattern": "(?:『([^』]+)』|《([^》]+)》)",
  "outlineOpenBracket": "【",
  "outlineCloseBracket": "】",
  "hardForbiddenTypos": [
    "梗米",
    "青梗"
  ],
  "contextReviewHints": [
    { "Term": "修為がようやく固まった", "Hint": "総括スローガン調の注意：破関や勘定は具体的な経絡の体感や帳簿の動作に落とし込んでください" },
    { "Term": "手弩",                   "Hint": "所持者の身分を確認してください（州県の通常の捕吏・下役人は軍用弩を携行できません）" },
    { "Term": "腹を割って話そう",       "Hint": "話者の身分を確認してください（温厚な医者や読書人に無頼漢風の切り出しをさせないこと）" },
    { "Term": "差額相殺",               "Hint": "現代ビジネス語の注意：対面の売買の差額は素直に釣り銭・銅銭の足し引きで書いてください" },
    { "Term": "頸動脈",                 "Hint": "現代解剖学用語の注意：古典仙侠の文脈では「首筋／喉元」が自然です" },
    { "Term": "視覚の死角",             "Hint": "現代用語の注意：古典文脈では「目の届かぬ盲点／物陰」等に改めてください" },
    { "Term": "独立換気",               "Hint": "現代不動産用語の注意：文脈を確認してください" },
    { "Term": "丹田本命真気",           "Hint": "ゲーム風属性複合語の注意：具体的な内丹修持の節目に分けて描写してください" },
    { "Term": "精血の刻印",             "Hint": "テンプレ語の注意：平明な検分・触媒反応の描写への書き換えを推奨します" },
    { "Term": "血契の繋がり",           "Hint": "テンプレ語の注意：平明な検分・触媒反応の描写への書き換えを推奨します" },
    { "Term": "大道を問う日",           "Hint": "帯コピー風スローガン調の注意：内面描写は目の前の具体的な利害と関門に落としてください" },
    { "Term": "利なき局には赴かず",     "Hint": "保身系スローガン宣言の注意：ラベル化された信条宣言は削ることを推奨します" },
    { "Term": "必死の険は争わず",       "Hint": "保身系スローガン宣言の注意：ラベル化された信条宣言は削ることを推奨します" }
  ],
  "contextReviewRegexes": [
    {
      "Name": "REALM_LEVEL_SUFFIX",
      "Pattern": "(候気|引気|通脈|築基|紫府|金丹|元嬰|陽神|錬神|合道|周天)境?(初期|前期|中期|後期|大円満|[一二三四五六七八九十]+層)",
      "Hint": "修行境界に初期／中期／後期／大円満や層数のレベル接尾辞を付けないでください"
    },
    {
      "Name": "MMO_STAT_PANEL_TERM",
      "Pattern": "(パッシブ護身|スキル反動|クールタイム|ステータス画面)",
      "Hint": "MMORPG・ゲームパネル用語が混入しています"
    }
  ],
  "clicheExpressions": [
    "目を輝かせ", "目をわずかに冷たくし", "口角を上げ", "瞳に閃きが走り", "冷気を吸い込",
    "針の落ちる音も聞こえる", "瞬く間に", "粉骨砕身", "急務である"
  ],
  "digits": { "零": 0, "〇": 0, "一": 1, "二": 2, "両": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9 },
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

function ConvertFrom-KanjiNumber([string]$s) {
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
        $unitChar = $Matches[2]
        $shortT = $Matches[3].Trim()
        $cleanFullTitle = ($trimmed -replace '^#{1,3}\s+', '').Trim()
        $chNum = ConvertFrom-KanjiNumber $numToken
        if ($numToken -notmatch '^\d+$') {
            $diChar = [char]0x7B2C
            $notices.Add("KANJI_NUMERAL_HEADING: '$cleanFullTitle' (parsed as #$chNum; prefer '${diChar}${chNum}${unitChar}' for consistency)")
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
            $detectedBookTitle = if ($Matches[1]) { $Matches[1] } else { $Matches[2] }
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
