param([switch]$Simulate, [switch]$Test, [string]$JavaExe = '')
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path -Parent $PSScriptRoot
$sdkConfig = Join-Path $env:APPDATA 'Garmin\ConnectIQ\current-sdk.cfg'
$sdkRoot = (Get-Content -Raw -Encoding UTF8 -LiteralPath $sdkConfig).Trim()
$javaCommand = Get-Command java -ErrorAction SilentlyContinue
if (!$JavaExe) { $JavaExe = if ($javaCommand) { $javaCommand.Source } else { 'D:\matlab\sys\java\jre\win64\jre\bin\java.exe' } }
if (!(Test-Path -LiteralPath $javaExe)) { throw 'Java missing. Install Java or configure scripts/build.ps1.' }
$localDir = Join-Path $projectRoot '.local'
$key = Join-Path $localDir 'signing_key.der'
New-Item -ItemType Directory -Force -Path $localDir,(Join-Path $projectRoot 'bin') | Out-Null
if (!(Test-Path -LiteralPath $key)) {
    $openssl = 'C:\Program Files\Git\usr\bin\openssl.exe'
    if (!(Test-Path -LiteralPath $openssl)) { throw 'OpenSSL missing; generate the developer key with the Monkey C extension.' }
    $ErrorActionPreference = 'Continue'
    $rawKey = Join-Path $localDir 'developer_key.der'
    if (!(Test-Path -LiteralPath $rawKey)) {
        & $openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:4096 -outform DER -out $rawKey 2>$null
    }
    & $openssl pkcs8 -topk8 -inform DER -outform DER -nocrypt -in $rawKey -out $key
    $ErrorActionPreference = 'Stop'
    if ($LASTEXITCODE -ne 0) { throw 'Signing key generation failed.' }
}
Push-Location $projectRoot
try {
    $testArgs = @()
    $outputFile = 'bin/SummitTimeline.prg'
    if ($Test) { $testArgs = @('-t'); $outputFile='bin/SummitTimelineTests.prg' }
    & $javaExe '-Dfile.encoding=UTF-8' -cp (Join-Path $sdkRoot 'bin\monkeybrains.jar') com.garmin.monkeybrains.Monkeybrains -f monkey.jungle -d fr255 -y $key -o $outputFile -w @testArgs
    if ($LASTEXITCODE -ne 0) { throw 'Compilation failed.' }
    if ($Simulate -or $Test) {
        if (!(Get-Process simulator -ErrorAction SilentlyContinue)) {
            throw 'Simulator not running. In VS Code run Monkey C: Start Simulator first.'
        }
        $runOutput = @(& $javaExe '-Dfile.encoding=UTF-8' -cp (Join-Path $sdkRoot 'bin\monkeybrains.jar') com.garmin.monkeybrains.monkeydodeux.MonkeyDoDeux -f (Join-Path $projectRoot $outputFile) -d fr255 -s (Join-Path $sdkRoot 'bin\shell.exe') @testArgs)
        $runCode = $LASTEXITCODE
        $runOutput | Tee-Object -FilePath (Join-Path $projectRoot 'bin\last-run.log')
        $runText = $runOutput -join "`n"
        if ($Test) {
            # SDK 9.3.1 can return 1 even when its test report says all tests passed.
            if ($runText -notmatch 'PASSED \(passed=\d+, failed=0, errors=0\)' -or $runText -match 'FAILED \(') { throw 'Simulator tests failed. See bin/last-run.log.' }
        } elseif ($runCode -ne 0) { throw 'Simulator session ended with an error. See bin/last-run.log.' }
    }
} finally { Pop-Location }
