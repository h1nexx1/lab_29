
import os
import json
import logging
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs


def classify(text):
    """Классификация текста по трём категориям"""
    # Базовая проверка типа и длины текста
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 200:
        raise ValueError('Текст: от 1 до 200 символов')
    
    # Приведение всего текста к нижнему регистру
    text = text.lower()

    # Простые правила классификации
    if 'ошиб' in text or 'завис' in text:
        return 'technical'
    elif 'оплат' in text or 'билет' in text:
        return 'payment'
    else:
        return 'other'


class Handler(BaseHTTPRequestHandler):
    """Обработка HTTP-запросов"""
    def log_message(self, fmt, *args): 
        """Отключение стандартного логирования"""
        pass

    def do_GET(self):
        """Обработка GET-запросов"""
        start = time.perf_counter()
        
        # Разбор пути запроса
        route = urlparse(self.path)
        
        # Статус по умолчанию успешный
        status = 200
        result = {}

        # Обработка маршрута /health
        if route.path == '/health':
            result = {'status': 'ok'}
            
        # Обработка маршрута /predict
        elif route.path == '/predict':
            # Получение текста из параметра query
            text = parse_qs(route.query).get('text', [''])[0]
            
            # Вызываем функцию классификации
            try:
                result['category'] = classify(text)
            except ValueError as e:
                # Возврат ошибки при некорректном тексте
                status, result = 400, {'error': str(e)}
                
        # Обработка ошибок маршрутов
        else:
            status, result = 404, {'error': 'not found'}

        # Форматируем ответ в JSON
        body = json.dumps(result, ensure_ascii=False).encode('utf-8')
        
        # Отправляем ответ клиенту
        self.send_response(status)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body)
        
        # Логирование времени отклика
        end = time.perf_counter()
        elapsed_time = round(end - start, 4)
        logging.info(f'{self.client_address[0]}:{self.client_port} '
                     f'- {route.path} - {elapsed_time:.4f}')


if __name__ == '__main__':
    # Настройка логгера
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s',
                        handlers=[
                            logging.StreamHandler(),
                            logging.FileHandler('server.log')
                        ])

    # Чтение порта из окружения или использование дефолта
    port = int(os.getenv('PORT', 8765))

    # Создание сервера
    server = HTTPServer(('localhost', port), Handler)
    print(f'Server running on port {port}')

    # Запуск сервера
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

