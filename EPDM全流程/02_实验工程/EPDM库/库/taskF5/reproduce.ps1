$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8=1
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$env:NODE_PATH="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules"
function Invoke-FiveStage([string]$FileName) {
 & $py $FileName
 if($LASTEXITCODE -ne 0){ throw $FileName }
}
Invoke-FiveStage physics.py
Invoke-FiveStage build.py
Invoke-FiveStage compat.py
node test.cjs $py
if($LASTEXITCODE -ne 0){throw 'test.cjs'}
Invoke-FiveStage measure.py
Push-Location ..
try {
 & $py -m unittest discover -s tests
 if($LASTEXITCODE -ne 0){throw 'unit tests'}
} finally { Pop-Location }
Invoke-FiveStage figures.py
Invoke-FiveStage proof.py
Invoke-FiveStage audit.py
