
import os
import json
import logging
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

# Настройка логирования
logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s',
                    handlers=[logging.StreamHandler()])

def classify(text):
    """Классификация текста"""
    # Проверка длины и типа аргумента
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 200:
        raise ValueError('Текст: от 1 до 200 символов')
    
    # Приведение текста к нижнему регистру
    text = text.lower()
    
    # Простая классификация
    if 'ошиб' in text or 'завис' in text:
        return 'technical'
    elif 'оплат' in text or 'билет' in text:
        return 'payment'
    else:
        return 'other'

class Handler(BaseHTTPRequestHandler):
    """Обработчик HTTP-запросов"""
    def log_message(self, fmt, *args):
        """Отключение логирования сообщений"""
        pass

    def do_GET(self):
        """Обработка GET-запросов"""
        start = time.perf_counter()
        
        # Парсинг пути
        route = urlparse(self.path)
        
        # Логирование начала обработки
        logging.info(f'{self.client_address[0]}:{self.client_port} - {route.path}')
        
        # Ответы на разные маршруты
        status = 200
        try:
            if route.path == '/health':
                # Проверка доступности сервиса
                result = {'status': 'ok'}
            elif route.path == '/predict':
                # Получение текста из параметра query
                text = parse_qs(route.query).get('text', [''])[0]
                
                # Обработка текста и получение категории
                category = classify(text)
                result = {'category': category}
            
            # Возвращаем ошибку 404 для неизвестных маршрутов
            else:
                status, result = 404, {'error': 'not found'}
        
        # Обработка ошибок проверки текста
        except ValueError as e:
            status, result = 400, {'error': str(e)}
        
        # Форматируем ответ в JSON и отправляем клиенту
        body = json.dumps(result, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(body)
        
        # Логирование завершения обработки
        end = time.perf_counter()
        elapsed_time = round(end - start, 4)
        logging.info(f'{self.client_address[0]}:{self.client_port} - {route.path} - {elapsed_time:.4f}s')

if __name__ == '__main__':
    # Чтение порта из переменной окружения или использование дефолтного значения
    port = int(os.getenv('PORT', 8765))
    
    # Создание сервера
    server = HTTPServer(('localhost', port), Handler)
    logging.info(f'Server started on port {port}')
    
    # Запуск сервера
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        # Завершение работы сервера
        server.server_close()
        logging.info('Server stopped')

shell
# Файл Dockerfile
FROM python:3.11-slim-bullseye

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

CMD ["python", "-m", "server"]

shell
# Файл requirements.txt
http-server
