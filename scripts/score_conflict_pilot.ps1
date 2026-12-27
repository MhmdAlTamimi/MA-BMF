# Fixed, adjacent ORIGINAL snapshots only. Gold labels are for scoring, never features.
$ErrorActionPreference = 'Stop'
$docs = (Get-Content data/processed/hoh-edited/dev/stream.json -Raw | ConvertFrom-Json -AsHashtable -DateKind String).episodes
$prior = @{}
$byId = @{}
foreach ($doc in $docs) {
    if ($doc.origin -ne 'HoH') { continue }
    $byId[$doc.id] = @{old=$prior[$doc.slot]; new=$doc}
    $prior[$doc.slot] = $doc
}
function Get-Prediction($policy, $pair) {
    # These keyword rules deliberately expose the limitations of relying on the question alone.
    $q = $pair.new.question
    if ($policy -eq 'retain') { return 'unresolved','retain','old' }
    if ($policy -eq 'scope' -and $q -match 'nationality' -and
        $pair.new.claim.StartsWith($pair.old.claim + ' ')) { return 'equivalent','merge','old' }
    if ($policy -eq 'scope' -and $q -match 'birth and death|leave .* for the second time') {
        return 'unresolved','defer','old'
    }
    return 'succession','advance','new'
}
$gold = Import-Csv reports/conflict-pilot.csv
if ($gold.Count -ne 5 -or @($gold.id | Sort-Object -Unique).Count -ne 5) { throw 'Unexpected pilot IDs' }
foreach ($policy in 'latest','retain','scope') {
    $rows = foreach ($label in $gold) {
        $pair = $byId[$label.id]
        if (!$pair.old -or $pair.old.id -ne $label.prior -or $pair.old.published -ge $pair.new.published) {
            throw "Invalid pair $($label.id)"
        }
        $assessment,$action,$side = Get-Prediction $policy $pair
        [pscustomobject]@{id=$label.id; assessment=($assessment -eq $label.assessment)
            action=($action -eq $label.action); current=($label.preferred -in @('either',$side))
            deferred=($action -eq 'defer')}
    }
    "$policy assessment=$(@($rows|Where-Object assessment).Count) action=$(@($rows|Where-Object action).Count) current=$(@($rows|Where-Object current).Count) deferred=$(@($rows|Where-Object deferred).Count)"
}
