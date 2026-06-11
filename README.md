# LiDAR SLAM робот для Gazebo и ROS 2 Humble

Учебный проект ROS 2/Gazebo для SLAM-навигации мобильного робота с 2D LiDAR.

## Что внутри

```text
ros2_ws/src/lidar_slam_robot/
  config/      # bridge, SLAM Toolbox, RViz
  launch/      # запуск симуляции и SLAM
  models/      # SDF-модель робота
  worlds/      # SDF-сцены
  lidar_slam_robot/
    keyboard_teleop.py
    odom_to_tf.py
    patrol_commander.py

scripts/       # сборка, запуск, управление и сохранение карт
maps/          # примеры карт
```

## Быстрый старт

Рекомендуемая среда: Ubuntu 22.04, ROS 2 Humble, Gazebo через `ros_gz`.
Лучше запускать проект в Ubuntu VM или на Linux-диске, а не на общей Windows-папке.

```bash
cd ~/lidar
./scripts/install_ubuntu_vm_deps.sh
source /opt/ros/humble/setup.bash
./scripts/build_linux.sh
./scripts/run_sim_linux.sh
```

Для WSL:

```powershell
wsl.exe -- bash -lc "cd /mnt/d/lidar && ./scripts/build_wsl.sh"
```

```bash
cd /mnt/d/lidar
./scripts/run_sim_wsl.sh
```

## Управление роботом

Запустите симуляцию в одном терминале, а во втором:

```bash
cd ~/lidar
./scripts/run_teleop_linux.sh
```

Клавиши:

```text
w / s      вперед / назад
a / d      поворот влево / вправо
space, x   остановка
+ / -      линейная скорость
[ / ]      угловая скорость
h          справка
Ctrl+C     выход
```

Не включайте ручное управление одновременно с `autostart_drive:=true`, потому что оба узла публикуют команды в `/cmd_vel`.

## Сохранение карты

После запуска SLAM:

```bash
cd ~/lidar
./scripts/save_map_linux.sh
```

Карты сохраняются в `results/maps/`.

## Экспериментальные сценарии

Доступны три комнаты:

- `empty` - пустая комната 20 x 20 м.
- `obstacle` - комната с коробками и колоннами.
- `complex` - комната с перегородками и препятствиями.

Пример запуска:

```bash
cd ~/lidar
./scripts/run_wsl_slam_scenario_map.sh empty 180
./scripts/run_wsl_slam_scenario_map.sh obstacle 180
./scripts/run_wsl_slam_scenario_map.sh complex 300
```

Скрипты записывают ROS-топики, метаданные и итоговую карту в `results/`.

## Windows Gazebo

В проекте также есть отдельная тестовая среда для нативного `gz-sim` в Windows.

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\start_win_gz_empty.ps1
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\start_win_gz_project.ps1
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\start_win_gz_project_with_teleop.ps1
```

Сохранить траекторию:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\save_win_gz_trajectory.ps1 -DurationSec 30
```

Остановить Gazebo:

```powershell
powershell -ExecutionPolicy Bypass -File D:\lidar\scripts\stop_win_gz.ps1
```
