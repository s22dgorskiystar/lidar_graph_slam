. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv
$world = New-WinGazeboProjectWorld

& $Script:Micromamba run -p $Script:GzEnv gz sim -s $world -r -v 3
