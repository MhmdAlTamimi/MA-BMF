# Run with PowerShell 7.5+ from the project root. Only derived outputs go under results/.
param([switch]$Download)
$ErrorActionPreference = 'Stop'
$root = 'results/conflict-review'
New-Item -ItemType Directory -Force $root | Out-Null
$releases = @{
    'google-research-datasets/rag_conflicts/81ba921dd684a93db41a7e9dda6b6a7c67348a88' = @('conflicts.jsonl')
    'jwallat/knowledge-conflicts-mutability/a3f62cf33b0c85f8fb110a5daa276399f50e63b6' = @('data/recent_changes/mutable_final.csv','data/recent_changes/stable_final.csv')
    'copenlu/dynamicqa/4c6d2cb15d6988c339443501ecdda84544462440' = @('Data/Temporal_final.csv','Data/Static_final.csv','Data/Disputable_final.csv')
    'TaoZhen1110/MemConflict/ec51d5d36e87f7665d1337f3a88cbde95fc2a964' = @('Data/Step4_4.jsonl')
}
foreach ($repo in $releases.Keys) {
    foreach ($path in $releases[$repo]) {
        $file = "$root/$(Split-Path $path -Leaf)"
        if ($Download) {
            Invoke-WebRequest "https://raw.githubusercontent.com/$repo/$path" -OutFile $file
        }
        if (!(Test-Path $file)) { Write-Warning "Skipped $file (use -Download)"; continue }
        if ($file.EndsWith('.csv')) {
            $rows = Import-Csv $file -WarningAction SilentlyContinue
            "$path $($rows.Count) rows"
        } elseif ($path -eq 'conflicts.jsonl') {
            Get-Content $file | ConvertFrom-Json -AsHashtable | Group-Object conflict_type | ForEach-Object {
                "$($_.Name) $($_.Count) answers=$(@($_.Group | Where-Object { $_.correct_answer.Trim() }).Count)"
            }
        } else {
            $profiles = Get-Content $file | ConvertFrom-Json -AsHashtable
            "$($profiles.Count) profiles"
            $profiles.Full_Session_Chain.Session_Questions | Group-Object conflict_type | ForEach-Object { "$($_.Name) $($_.Count)" }
        }
    }
}

function Read-ReviewJson($path) {
    Get-Content $path -Raw | ConvertFrom-Json -AsHashtable -DateKind String
}

# Purposeful development examples. Labels describe the question's referent, never factual correctness.
$groups = @{
    role = 12,20,35,60,68,72,73,85,91,96,164,199,202,205,219
    fixed = 16,24,46,49,75,77,83,133,144,168,180,188,238
    wording = 109
}
$last = @{}
$pairs = foreach ($doc in (Read-ReviewJson 'data/processed/hoh-edited/dev/stream.json').episodes) {
    if ($doc.origin -ne 'HoH') { continue }
    $prior = $last[$doc.slot]
    $last[$doc.slot] = $doc
    if (!$prior) { continue }
    $group = @($groups.Keys | Where-Object { $groups[$_] -contains [int]$doc.id.Substring(2) })
    if ($group.Count -gt 1) { throw "Duplicate annotation $($doc.id)" }
    [pscustomobject]@{id=$doc.id;prior=$prior.id;slot=$doc.slot;question=$doc.question;old=$prior.claim;new=$doc.claim
        oldSnapshot=$prior.published;newSnapshot=$doc.published;scope=($group -join '')
        oldText=$prior.text;newText=$doc.text}
}
if ($pairs.Count -ne 88 -or @($pairs | Where-Object scope).Count -ne 29) { throw 'HoH sample changed' }
$pairs | Export-Csv "$root/hoh-pairs.csv"
$hohPath = 'results/hoh-edited/dev/metrics.json'
if (Test-Path $hohPath) {
    $hoh = Read-ReviewJson $hohPath
    foreach ($method in $hoh.Keys) {
        foreach ($name in $groups.Keys) {
            $ids = ($pairs | Where-Object scope -eq $name).id
            $sample = @($hoh[$method].rows | Where-Object { $_.episode -in $ids })
            if ($sample.Count -ne $ids.Count) { throw "Missing HoH scores $method" }
            "$method $name n=$($sample.Count) accepted=$(@($sample|Where-Object accepted).Count) correct=$(@($sample|Where-Object outcome -eq 'correct').Count)"
        }
    }
} else { Write-Warning 'HoH saved scores unavailable' }

$path = 'results/wikidata-synthetic-v2/dev/metrics.json'
if (!(Test-Path $path)) { Write-Warning 'Wikidata saved scores unavailable'; return }
$metrics = Read-ReviewJson $path
$all = foreach ($method in $metrics.Keys) {
    $run = $metrics[$method]
    $flags = @{}
    foreach ($r in $run.conflict.rows) { $flags[$r.episode] = $r }
    foreach ($d in $run.decisions) {
        $r = $flags[$d.episode]
        if (!$r -or $r.accepted -ne $d.accepted) { throw "Inconsistent join $method $($d.episode)" }
        [pscustomobject]@{method=$method;id=$d.episode;kind=$d.case;prior=$d.before[0];claim=$d.claim
            after=($d.after -join '|');flag=$r.detected;adopt=$r.accepted;clash=$r.clash}
    }
}
$all | Export-Csv "$root/decisions.csv"
$shared = @($all | Group-Object id | Where-Object {
    $_.Count -eq $metrics.Count -and @($_.Group.prior | Sort-Object -Unique).Count -eq 1
} | ForEach-Object Name)
foreach ($set in 'own','shared') {
    $all | Where-Object { $set -eq 'own' -or $_.id -in $shared } | Group-Object method,kind | ForEach-Object {
        $g = $_.Group
        "$set $($_.Name) n=$($g.Count) flagged=$(@($g|Where-Object flag).Count) adopted=$(@($g|Where-Object adopt).Count) both=$(@($g|Where-Object { $_.flag -and $_.adopt }).Count)"
    }
}
