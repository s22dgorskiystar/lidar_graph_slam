from pathlib import Path
import json
items = [
('D:/lidar/vkr_graph_assets/gazebo_ros_control.png','Рисунок 2 - Схема каналов управления и формирования карты'),
('D:/lidar/vkr_graph_assets/ius_structure.png','Рисунок 3 - Обобщенная структура информационно-управляющей системы'),
('D:/lidar/vkr_graph_assets/module_interaction.png','Рисунок 4 - Алгоритм взаимодействия программных модулей'),
('D:/lidar/vkr_graph_assets/autonomous_algo.png','Рисунок 5 - Алгоритм автономного движения мобильного робота'),
('D:/lidar/vkr_graph_assets/scan_algo.png','Рисунок 6 - Алгоритм формирования лазерного скана'),
('D:/lidar/vkr_graph_assets/save_data_algo.png','Рисунок 7 - Алгоритм сохранения карты и траектории'),
('D:/lidar/vkr_graph_assets/sim_scenes.png','Рисунок 8 - Созданные сцены помещений'),
('D:/lidar/vkr_graph_assets/robot_model.png','Рисунок 9 - Модель мобильного робота с оптическим дальномером'),
('D:/lidar/vkr_graph_assets/kinematic_model.png','Рисунок 10 - Кинематическая модель дифференциального мобильного робота'),
('D:/lidar/vkr_graph_assets/drive_control.png','Рисунок 11 - Структура системы управления приводами робота'),
('D:/lidar/vkr_graph_assets/base_map.png','Рисунок 12 - Базовая карта и траектория движения в экспериментальной сцене'),
('D:/lidar/vkr_graph_assets/route_table.png','Таблица 1 - Результаты выполнения трех маршрутов в базовой сцене'),
('D:/lidar/vkr_graph_assets/map_compare.png','Рисунок 13 - Сравнение построенной карты и эталонной сцены'),
('D:/lidar/vkr_graph_assets/noise_map.png','Рисунок 14 - Карта при увеличенном шуме измерений'),
('D:/lidar/vkr_graph_assets/noise_table.png','Таблица 2 - Сравнение нормального и шумного проезда'),
('D:/lidar/vkr_graph_assets/loc_table.png','Таблица 3 - Результаты оценки локализации'),
('D:/lidar/vkr_graph_assets/map_eval_table.png','Таблица 4 - Результаты оценки построенных карт'),
('D:/lidar/vkr_graph_assets/speed_chart.png','Рисунок 15 - Зависимость точности карты от скорости движения робота'),
('D:/lidar/vkr_graph_assets/objects_chart.png','Рисунок 16 - Зависимость точности карты от числа объектов-ориентиров'),
]
idx=92
batches=[]
for bi in range(0,len(items),5):
    req=[]; imgs=[]
    for path, cap in items[bi:bi+5]:
        text=cap+'\n'
        req.append({'insertText': {'location': {'index': idx, 'tabId': 't.0'}, 'text': text}})
        idx += len(text)
        req.append({'insertInlineImage': {'location': {'index': idx, 'tabId': 't.0'}, 'uri': path, 'objectSize': {'width': {'magnitude': 430, 'unit': 'PT'}}}})
        imgs.append(path)
        idx += 1
        req.append({'insertText': {'location': {'index': idx, 'tabId': 't.0'}, 'text': '\n\n'}})
        idx += 2
    batches.append((req, imgs))
for i,(req,imgs) in enumerate(batches,1):
    print('---BATCH',i,'---')
    print(json.dumps({'requests': req, 'image_uris': imgs}, ensure_ascii=False, separators=(',',':')))
