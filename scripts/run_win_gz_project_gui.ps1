. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv

& $Script:Micromamba run -p $Script:GzEnv gz sim -g -v 3
