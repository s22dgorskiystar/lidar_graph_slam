. "$PSScriptRoot\win_gz_common.ps1"

Set-WinGazeboEnv
Enable-WinGzRobot

$linearSpeed = 0.35
$angularSpeed = 0.9
$currentLinear = 0.0
$currentAngular = 0.0
$commandHoldMs = 1000
$loopSleepMs = 20
$lastPublishLinear = [double]::NaN
$lastPublishAngular = [double]::NaN
$commandDeadline = Get-Date
$lastStatusAt = Get-Date

function Show-Help {
    Write-Host ""
    Write-Host "Native Windows Gazebo teleop"
    Write-Host ""
    Write-Host "  W / S      forward / backward"
    Write-Host "  A / D      turn left / right"
    Write-Host "  Space / X  stop"
    Write-Host "  R          reset robot to start pose"
    Write-Host "  + / -      change linear speed"
    Write-Host "  [ / ]      change angular speed"
    Write-Host "  H          help"
    Write-Host "  Q          quit"
    Write-Host ""
    Write-Host ("  linear  = {0:N2} m/s" -f $linearSpeed)
    Write-Host ("  angular = {0:N2} rad/s" -f $angularSpeed)
    Write-Host ""
}

function Get-StatusLabel {
    if ([Math]::Abs($currentLinear) -lt 0.001 -and [Math]::Abs($currentAngular) -lt 0.001) {
        return "stop"
    }
    if ($currentLinear -gt 0.0) {
        return "forward"
    }
    if ($currentLinear -lt 0.0) {
        return "backward"
    }
    if ($currentAngular -gt 0.0) {
        return "turn-left"
    }
    return "turn-right"
}

function Publish-IfChanged {
    if ([Math]::Abs($currentLinear - $lastPublishLinear) -lt 0.001 -and
        [Math]::Abs($currentAngular - $lastPublishAngular) -lt 0.001) {
        return
    }

    Send-WinGzTwist -LinearX $currentLinear -AngularZ $currentAngular
    $script:lastPublishLinear = $currentLinear
    $script:lastPublishAngular = $currentAngular
}

Show-Help

try {
    while ($true) {
        while ([Console]::KeyAvailable) {
            $key = [Console]::ReadKey($true)
            switch ($key.Key) {
                'W' {
                    $currentLinear = $linearSpeed
                    $currentAngular = 0.0
                    $commandDeadline = (Get-Date).AddMilliseconds($commandHoldMs)
                }
                'S' {
                    $currentLinear = -1 * $linearSpeed
                    $currentAngular = 0.0
                    $commandDeadline = (Get-Date).AddMilliseconds($commandHoldMs)
                }
                'A' {
                    $currentLinear = 0.0
                    $currentAngular = $angularSpeed
                    $commandDeadline = (Get-Date).AddMilliseconds($commandHoldMs)
                }
                'D' {
                    $currentLinear = 0.0
                    $currentAngular = -1 * $angularSpeed
                    $commandDeadline = (Get-Date).AddMilliseconds($commandHoldMs)
                }
                'Spacebar' {
                    $currentLinear = 0.0
                    $currentAngular = 0.0
                    $commandDeadline = Get-Date
                }
                'X' {
                    $currentLinear = 0.0
                    $currentAngular = 0.0
                    $commandDeadline = Get-Date
                }
                'R' {
                    $currentLinear = 0.0
                    $currentAngular = 0.0
                    $commandDeadline = Get-Date
                    Publish-IfChanged
                    Reset-WinGzWorld
                    Write-Host "world reset to start pose"
                }
                'OemPlus' {
                    $linearSpeed = [Math]::Min($linearSpeed + 0.05, 1.5)
                    Write-Host ("linear = {0:N2} m/s" -f $linearSpeed)
                }
                'Add' {
                    $linearSpeed = [Math]::Min($linearSpeed + 0.05, 1.5)
                    Write-Host ("linear = {0:N2} m/s" -f $linearSpeed)
                }
                'OemMinus' {
                    $linearSpeed = [Math]::Max($linearSpeed - 0.05, 0.05)
                    Write-Host ("linear = {0:N2} m/s" -f $linearSpeed)
                }
                'Subtract' {
                    $linearSpeed = [Math]::Max($linearSpeed - 0.05, 0.05)
                    Write-Host ("linear = {0:N2} m/s" -f $linearSpeed)
                }
                'Oem4' {
                    $angularSpeed = [Math]::Max($angularSpeed - 0.10, 0.10)
                    Write-Host ("angular = {0:N2} rad/s" -f $angularSpeed)
                }
                'Oem6' {
                    $angularSpeed = [Math]::Min($angularSpeed + 0.10, 3.0)
                    Write-Host ("angular = {0:N2} rad/s" -f $angularSpeed)
                }
                'H' { Show-Help }
                'Q' { break 2 }
            }

            Publish-IfChanged
        }

        $now = Get-Date
        if ($now -gt $commandDeadline -and
            ([Math]::Abs($currentLinear) -ge 0.001 -or [Math]::Abs($currentAngular) -ge 0.001)) {
            $currentLinear = 0.0
            $currentAngular = 0.0
            Publish-IfChanged
        }

        if (($now - $lastStatusAt).TotalSeconds -ge 3.0) {
            Write-Host ("status: {0}, linear={1:N2} m/s, angular={2:N2} rad/s" -f (Get-StatusLabel), $currentLinear, $currentAngular)
            $lastStatusAt = $now
        }

        Start-Sleep -Milliseconds $loopSleepMs
    }
}
finally {
    $currentLinear = 0.0
    $currentAngular = 0.0
    Publish-IfChanged
    Send-WinGzTwist -LinearX 0.0 -AngularZ 0.0
}
