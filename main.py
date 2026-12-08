
import os
import json
import logging
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer


def classify(text):
    """Простая функция классификации текста"""
    if not isinstance(text, str) or not 1 <= len(text.strip()) <= 200:
        raise ValueError('Текст: от 1 до 200 символов')
    
    # Приведение ко всему нижнему регистру для упрощения сравнения
    text = text.lower()

    # Простые правила классификации
    if ('ошиб' in text or 'завис' in text):
        return 'technical'
    elif ('оплат' in text or 'билет' in text):
        return 'payment'
    else:
        return 'other'


class Handler(BaseHTTPRequestHandler):
    """Обработчик HTTP-запросов"""
    def log_message(self, fmt, *args):  
        # Отключаем стандартный логгинг сервера
        return

    def do_GET(self):
        """Обработка GET-запросов"""
        start = time.perf_counter()
        
        # Парсинг пути и параметров
        route = urllib.parse.urlparse(self.path)
        
        # Стартуем с статуса 200
        status = 200
        try:
            # Обработка маршрута '/health'
            if route.path == '/health':
                result = {'status': 'ok'}
            
            # Обработка маршрута '/predict'
            elif route.path == '/predict':
                # Получаем параметр text из query
                text = urllib.parse.parse_qs(route.query).get('text', [''])[0]
                
                # Вызываем функцию классификации
                result = {'category': classify(text)}
            
            # Обработка ошибок маршрутов
            else:
                status, result = 404, {'error': 'not found'}
        
        # Обработка исключений при неверных входных данных
        except ValueError as e:
            status, result = 400, {'error': str(e)}
        
        # Форматируем тело ответа в JSON
        body = json.dumps(result, ensure_ascii=False).encode('utf-8')
        
        # Отправляем заголовок ответа
        self.send_response(status)
        self.send_header('Content-Length', len(body))
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        
        # Отправляем тело ответа
        self.wfile.write(body)
        
        # Логируем время отклика
        end = time.perf_counter()
        logging.info(f'{self.command} {route.path} {round(end-start, 4)}s')


if __name__ == '__main__':
    # Настраиваем логгер
    logging.basicConfig(level=logging.INFO,
                        format='%(asctime)s - %(levelname)s - %(message)s',
                        handlers=[
                            logging.StreamHandler(),
                            logging.FileHandler('server.log')
                        ])

    # Устанавливаем параметры сервера
    server_address = ('', int(os.getenv('PORT', 8765)))
    httpd = HTTPServer(server_address, Handler)

    # Запускаем сервер
    print(f'Server running on port {server_address[1]}...')
    httpd.serve_forever()
