. "$PSScriptRoot\win_gz_common.ps1"

& $Script:Micromamba run -p $Script:GzEnv gz sim -g -v 3
