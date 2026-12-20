$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$platform = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $here))
$repo = Join-Path (Split-Path -Parent $platform) '参考项目'
$before = (& git -C $repo rev-parse HEAD).Trim()
& '<local-python>\Python310\python.exe' -X utf8 (Join-Path $here 'capstone_evaluator.py') --out (Join-Path $here 'report.example.json') | Out-Null
$after = (& git -C $repo rev-parse HEAD).Trim()
if ($before -ne $after) { throw "参考项目 HEAD changed: $before -> $after" }
Write-Output "head_unchanged=$before"
Write-Output "report=$(Join-Path $here 'report.example.json')"