Get-Process -Name ruby,gz-sim-main,gz-sim-gui-client,gz,gz-transport-topic,gz-transport-service -ErrorAction SilentlyContinue | Stop-Process -Force
