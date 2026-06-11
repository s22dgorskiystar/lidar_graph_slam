. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv
$linear = (0.25).ToString("0.######", [System.Globalization.CultureInfo]::InvariantCulture)
$angular = (0.0).ToString("0.######", [System.Globalization.CultureInfo]::InvariantCulture)
$msg = "linear: { x: $linear } angular: { z: $angular }"
Write-Host $msg
& $Script:GzTopicExe -t /model/lidar_bot/enable -m gz.msgs.Boolean -p 'data: true'
& $Script:GzTopicExe -t /cmd_vel -m gz.msgs.Twist -p $msg
