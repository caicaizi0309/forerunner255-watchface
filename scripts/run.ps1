param([switch]$Test)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$sdk=(Get-Content -Raw -Encoding UTF8 (Join-Path $env:APPDATA 'Garmin\ConnectIQ\current-sdk.cfg')).Trim()
# Launch a visible simulator for the user. Never terminate an existing process automatically.
if (!(Get-Process simulator -ErrorAction SilentlyContinue)) {
    Start-Process -FilePath (Join-Path $sdk 'bin\simulator.exe') -WorkingDirectory (Join-Path $sdk 'bin') | Out-Null
}
$ready=$false
for($attempt=0;$attempt -lt 30 -and !$ready;$attempt++) {
    for($port=1234;$port -le 1238 -and !$ready;$port++) {
        $client=New-Object System.Net.Sockets.TcpClient
        try {
            $connection=$client.ConnectAsync('127.0.0.1',$port)
            if($connection.Wait(150) -and $client.Connected) {
                $stream=$client.GetStream(); $stream.ReadTimeout=300
                $buffer=New-Object byte[] 256
                $count=$stream.Read($buffer,0,$buffer.Length)
                $ready=[Text.Encoding]::ASCII.GetString($buffer,0,$count).Contains('A garmin device')
            }
        } catch {} finally { $client.Dispose() }
    }
    if(!$ready){Start-Sleep -Milliseconds 200}
}
if(!$ready){throw 'Simulator did not become ready. Close the stalled simulator in Task Manager, then run again.'}
if($Test){& (Join-Path $PSScriptRoot 'build.ps1') -Test}
else {& (Join-Path $PSScriptRoot 'build.ps1') -Simulate}
