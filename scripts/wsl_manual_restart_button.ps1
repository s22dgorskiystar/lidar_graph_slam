Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$Root = "D:\lidar"
$StartScript = Join-Path $Root "scripts\start_wsl_manual_slam_console_map.ps1"

$Form = New-Object System.Windows.Forms.Form
$Form.Text = "WSL SLAM control"
$Form.Width = 260
$Form.Height = 130
$Form.StartPosition = "CenterScreen"
$Form.TopMost = $true
$Form.FormBorderStyle = "FixedDialog"
$Form.MaximizeBox = $false

$Label = New-Object System.Windows.Forms.Label
$Label.Text = "Gazebo + SLAM + RViz"
$Label.AutoSize = $true
$Label.Location = New-Object System.Drawing.Point(22, 18)
$Label.Font = New-Object System.Drawing.Font("Segoe UI", 10)
$Form.Controls.Add($Label)

$Button = New-Object System.Windows.Forms.Button
$Button.Text = "Restart"
$Button.Width = 200
$Button.Height = 36
$Button.Location = New-Object System.Drawing.Point(22, 52)
$Button.Font = New-Object System.Drawing.Font("Segoe UI", 10)
$Form.Controls.Add($Button)

$Button.Add_Click({
    $Button.Enabled = $false
    $Button.Text = "Restarting..."
    $Form.Refresh()

    Start-Process -FilePath "wsl.exe" `
        -ArgumentList @("-d", "Ubuntu-22.04", "--", "bash", "-lc", "cd /mnt/d/lidar && ./scripts/stop_wsl.sh") `
        -Wait `
        -WindowStyle Hidden

    Start-Process -FilePath "powershell.exe" `
        -ArgumentList @("-ExecutionPolicy", "Bypass", "-File", $StartScript, "-NoButton") `
        -WindowStyle Hidden

    Start-Sleep -Seconds 2
    $Button.Text = "Restart"
    $Button.Enabled = $true
})

[void]$Form.ShowDialog()
