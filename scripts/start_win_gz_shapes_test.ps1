$gzBin = "D:\lidar\.win-gz\Library\bin"

& powershell -ExecutionPolicy Bypass -File "D:\lidar\scripts\stop_win_gz.ps1"
Start-Sleep -Seconds 1

$cmd = @"
`$env:PATH = 'D:\lidar\.win-gz\Library\bin;D:\lidar\.win-gz\Library\usr\bin;D:\lidar\.win-gz\Scripts;D:\lidar\.win-gz;' + `$env:PATH
Set-Location '$gzBin'
& '$gzBin\gz.bat' sim shapes.sdf -v 4
"@

Start-Process powershell -ArgumentList @(
    "-ExecutionPolicy", "Bypass",
    "-Command", $cmd
) -WorkingDirectory $gzBin

Write-Host "Started Gazebo shapes.sdf test"
