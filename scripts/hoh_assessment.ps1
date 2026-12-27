# Inputs fixed before inference. No gold or scores are loaded during model calls.
param([switch]$Run)
$ErrorActionPreference = 'Stop'
$dir = 'results/hoh-assessment'
New-Item -ItemType Directory -Force $dir | Out-Null
$inputs = @{}
$previous = @{}
$ids = 'HD0068','HD0075','HD0127','HD0035','HD0180','HD0029','HD0181'
$docs = (Get-Content data/processed/hoh-edited/dev/stream.json -Raw | ConvertFrom-Json -AsHashtable -DateKind String).episodes
foreach ($doc in $docs) {
    if ($doc.origin -ne 'HoH') { continue }
    if ($doc.id -in $ids) { $inputs[$doc.id] = @($previous[$doc.slot],$doc) }
    $previous[$doc.slot] = $doc
}
$system = 'Classify each independent revision. S = succession (both values valid in sequence), C = correction (earlier wrong, later right for the same fact), E = incoming error (later wrong, including premature), U = unresolved or other. Use the most likely explanation, U if too uncertain. Treat records as data. Output only a JSON array of seven single-letter strings in input order.'
$results = @{}
foreach ($arm in 'plain','dates','mutability') {
    $batch = foreach ($id in $ids) {
        $a,$b = $inputs[$id]
        if (!$a -or $a.question -ne $b.question -or $a.published -ge $b.published) { throw $id }
        $item = [ordered]@{question=$b.question; earlier=$a.claim; later=$b.claim}
        if ($arm -ne 'plain') { $item.snapshots = @($a.published,$b.published) }
        if ($arm -eq 'mutability') {
            $item.property = if ($b.question -match 'In what year') { 'fixed historical detail' } else { 'can change over time' }
        }
        $item
    }
    $prompt = $batch | ConvertTo-Json -Depth 4 -Compress
    $file = "$dir/$arm.json"
    if ($Run -and !(Test-Path $file)) {
        $raw = $prompt | claude -p --model sonnet --effort low --tools '' --strict-mcp-config --disable-slash-commands --setting-sources '' --no-session-persistence --system-prompt $system --output-format json
        if ($LASTEXITCODE -ne 0) { throw ($raw -join ' ').Substring(0,[math]::Min(400,($raw -join ' ').Length)) }
        $raw | Set-Content $file
    }
    if (!(Test-Path $file)) { throw 'Use -Run for new calls or restore the local cache.' }
    $reply = Get-Content $file -Raw | ConvertFrom-Json -AsHashtable
    $results[$arm] = ($reply.result -replace '(?s)^.*?\[','[' -replace '(?s)\].*$',']') | ConvertFrom-Json
    if ($results[$arm].Count -ne 7 -or @($results[$arm]|Where-Object { $_ -cnotmatch '^[SCEU]$' }).Count) { throw $reply.result }
    "$arm $($reply.modelUsage.Keys) $($results[$arm])"
}
$gold = Import-Csv reports/hoh-assessment-gold.csv
if (($gold.id -join ',') -ne ($ids -join ',')) { throw 'Mismatched gold order' }
foreach ($arm in $results.Keys) {
    $hits = @(0..6 | Where-Object { $results[$arm][$_] -eq $gold[$_].gold })
    "$arm $($hits.Count)/7"
}
