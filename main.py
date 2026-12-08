
import os
import json
import logging
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

def classify(text):
    # Проверка длины и типа аргумента
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 200:
        raise ValueError('Текст: от 1 до 200 символов')
    
    # Приведение всего текста к нижнему регистру
    text = text.lower()

    # Простая классификация по ключевым словам
    if 'ошиб' in text or 'завис' in text:
        return 'technical'
    elif 'оплат' in text or 'билет' in text:
        return 'payment'
    else:
        return 'other'

class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args): 
        pass

    def do_GET(self):
        start = time.perf_counter()
        
        # Парсинг маршрута и получение параметров
        route = urlparse(self.path)
        status = 200
        
        try:
            if route.path == '/health':
                # Ответ на health-запрос
                result = {'status': 'ok'}
            
            elif route.path == '/predict':
                # Получение текста из параметра query
                text = parse_qs(route.query).get('text', [''])[0]
                
                # Вызываем функцию классификации
                result = {'category': classify(text)}
            
            else:
                # Обработка ошибок маршрутов
                status, result = 404, {'error': 'not found'}
        
        except ValueError as e:
            # Обработка ошибок проверки валидности текста
            status, result = 400, {'error': str(e)}
        
        # Форматируем ответ в JSON и отправляем клиенту
        body = json.dumps(result, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body)

        # Логирование времени отклика
        end = time.perf_counter()
        logging.info(f'{self.client_address[0]}:{self.client_port} '
                     f'- "{self.command} {self.path}" '
                     f'{round((end-start)*1000, 3)} ms')

if __name__ == '__main__':
    # Настройка логирования
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s',
                        filename='server.log',
                        filemode='a')

    # Установка порта и запуска сервера
    server_address = ('', int(os.getenv('PORT', 8765)))
    httpd = HTTPServer(server_address, Handler)
    print(f'Server running on port {server_address[1]}')

    # Запуск сервера
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.socket.close()


### Что сделано:
- Реализована функция классификации `classify()`, принимающая текст и возвращающая категорию.
- Создан класс-обработчик HTTP-запросов `Handler`, реализующий методы для `/health` и `/predict`.
- Добавлено логирование времени отклика каждого запроса в файл `server.log`.
- Сервер настроен на использование порта из переменных окружения (по умолчанию 8765).
- При нажатии `Ctrl+C` сервер корректно завершает работу.

Для успешного прохождения лабораторной рекомендуется создать Docker-контейнер и протестировать проект через Docker-compose, следуя дальнейшим указаниям преподавателя.