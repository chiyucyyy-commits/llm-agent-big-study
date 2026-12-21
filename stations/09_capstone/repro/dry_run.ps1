$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$platform = Split-Path -Parent (Split-Path -Parent (Split-Path -Parent $here))
if ($env:REFERENCE_REPO) { $repo = $env:REFERENCE_REPO } else { $repo = Join-Path (Split-Path -Parent $platform) '参考项目' }
if ($env:PYTHON) { $python = $env:PYTHON } else { $python = 'python' }
$before = (& git -C $repo rev-parse HEAD).Trim()
& $python -X utf8 (Join-Path $here 'capstone_evaluator.py') --out (Join-Path $here 'report.example.json') | Out-Null
$after = (& git -C $repo rev-parse HEAD).Trim()
if ($before -ne $after) { throw "参考项目 HEAD changed: $before -> $after" }
Write-Output "head_unchanged=true"
Write-Output "report=$(Join-Path $here 'report.example.json')"