# LiDAR SLAM Robot

Учебный проект на ROS 2 Humble и Gazebo Sim: симуляция мобильного робота с 2D LiDAR, построение карты помещения и управление роботом вручную или по маршруту.

## Возможности

- Модель дифференциального робота и несколько тестовых миров Gazebo.
- Обмен данными между Gazebo и ROS 2 через `ros_gz_bridge`.
- Построение карты с помощью SLAM Toolbox.
- Управление с клавиатуры и запуск экспериментальных маршрутов.
- Сохранение карт, траекторий, rosbag и метаданных эксперимента.
- Дополнительные сценарии для WSL 2 и нативного Gazebo на Windows.

## Требования

Основной сценарий рассчитан на Ubuntu 22.04, ROS 2 Humble и Gazebo Sim через `ros_gz`. На Windows рекомендуется запускать ROS 2 в WSL 2, а репозиторий хранить внутри файловой системы Ubuntu, например в `~/lidar`.

Если ROS 2 Humble и зависимости уже установлены, пропустите установочный скрипт.

## Быстрый запуск

В Ubuntu 22.04 или терминале Ubuntu в WSL 2:

```bash
git clone https://github.com/s22dgorskiystar/lidar.git
cd lidar

# Выполнить один раз на новой системе; скрипт устанавливает системные пакеты через sudo.
./scripts/install_ubuntu_vm_deps.sh

source /opt/ros/humble/setup.bash
./scripts/build_linux.sh
./scripts/run_sim_linux.sh
```

Для запуска RViz вместе с симуляцией:

```bash
./scripts/run_sim_linux.sh use_rviz:=true
```

### Управление с клавиатуры

Оставьте симуляцию запущенной и откройте второй терминал:

```bash
cd ~/lidar
source /opt/ros/humble/setup.bash
./scripts/run_teleop_linux.sh
```

Клавиши управления:

| Клавиша | Действие |
| --- | --- |
| `W` / `S` | Вперёд / назад |
| `A` / `D` | Поворот влево / вправо |
| `Space` или `X` | Остановить робота |
| `+` / `-` | Изменить линейную скорость |
| `[` / `]` | Изменить угловую скорость |
| `H` | Показать справку |
| `Ctrl+C` | Выйти |

Не запускайте ручное управление одновременно с `autostart_drive:=true`: оба узла публикуют команды в `/cmd_vel`.

### Сохранение карты

Пока SLAM работает, выполните в отдельном терминале:

```bash
cd ~/lidar
source /opt/ros/humble/setup.bash
./scripts/save_map_linux.sh
```

Скрипт сохраняет карту в `results/maps/`. Эта папка не отслеживается Git.

## Сценарии экспериментов

В WSL 2 можно запустить автоматический маршрут, записать данные и сохранить карту:

```bash
./scripts/run_wsl_slam_scenario_map.sh empty 180
./scripts/run_wsl_slam_scenario_map.sh obstacle 180
./scripts/run_wsl_slam_scenario_map.sh complex 300
```

Сценарий принимает название мира и длительность в секундах. По умолчанию доступны `empty`, `obstacle` и `complex`. Скрипт сохраняет карты в `results/maps/`, rosbag в `results/bags/`, а параметры запуска — в `results/metadata/`.

## Нативный Gazebo на Windows

В репозитории есть экспериментальные PowerShell-сценарии для нативного `gz-sim`. Запускайте команды из корневой папки проекта:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start_win_gz_empty.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start_win_gz_project.ps1
powershell -ExecutionPolicy Bypass -File .\scripts\start_win_gz_project_with_teleop.ps1
```

Для сохранения траектории:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\save_win_gz_trajectory.ps1 -DurationSec 30
```

Остановить Gazebo:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\stop_win_gz.ps1
```

## Структура проекта

```text
ros2_ws/src/lidar_slam_robot/
  config/              # Настройки bridge, SLAM Toolbox и RViz
  launch/              # Запуск симуляции и SLAM
  lidar_slam_robot/    # Узлы ROS 2
  models/              # Модели Gazebo
  urdf/                # Описание робота
  worlds/              # Тестовые сцены

scripts/               # Сборка, запуск, управление и анализ экспериментов
maps/                  # Примеры карт
docs/
  reports/             # Отчёты и материалы проекта
  reference/           # Выгрузки и вспомогательные текстовые материалы
results/               # Создаваемые карты и данные экспериментов
```
