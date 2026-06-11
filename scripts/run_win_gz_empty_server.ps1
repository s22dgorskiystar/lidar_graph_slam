. "$PSScriptRoot\win_gz_common.ps1"

param(
    [string]$World = $Script:DefaultWorld
)

& $Script:Micromamba run -p $Script:GzEnv gz sim -s $World -r -v 3
