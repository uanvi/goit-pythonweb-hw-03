import json
import mimetypes
import urllib.parse
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

# Jinja2 setup
env = Environment(loader=FileSystemLoader('.'))

class HttpHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        pr_url = urllib.parse.urlparse(self.path)
        if pr_url.path == '/':
            self.send_html_file('index.html')
        elif pr_url.path == '/message':
            self.send_html_file('message.html')
        elif pr_url.path == '/read':
            self.read_messages_page('read.html')
        elif pr_url.path == '/style.css':
            self.send_static('style.css')
        elif pr_url.path == '/logo.png':
            self.send_static('logo.png')
        else:
            self.send_html_file('error.html', 404)

    def do_POST(self):
        if self.path == '/message':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data_parse = urllib.parse.parse_qs(post_data.decode('utf-8'))
            
            username = data_parse.get('username', [''])[0]
            message = data_parse.get('message', [''])[0]
            
            self.save_message(username, message)
            
            # Redirect to home
            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
        else:
            self.send_html_file('error.html', 404)

    def send_html_file(self, filename, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        with open(filename, 'rb') as fd:
            self.wfile.write(fd.read())

    def send_static(self, filename):
        self.send_response(200)
        mt = mimetypes.guess_type(filename)
        if mt:
            self.send_header("Content-type", mt[0])
        else:
            self.send_header("Content-type", 'text/plain')
        self.end_headers()
        with open(filename, 'rb') as file:
            self.wfile.write(file.read())

    def read_messages_page(self, filename):
        messages = self.load_messages()
        template = env.get_template(filename)
        html_content = template.render(messages=messages)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(html_content.encode('utf-8'))

    def save_message(self, username, message):
        storage_dir = Path("storage")
        storage_dir.mkdir(exist_ok=True)
        
        data_file = storage_dir / "data.json"
        
        if data_file.exists():
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
        else:
            data = {}
        
        timestamp = str(datetime.now())
        data[timestamp] = {
            "username": username,
            "message": message
        }
        
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load_messages(self):
        storage_dir = Path("storage")
        data_file = storage_dir / "data.json"
        
        if data_file.exists():
            with open(data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

def run(server_class=HTTPServer, handler_class=HttpHandler):
    server_address = ('', 3000)
    http = server_class(server_address, handler_class)
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        http.server_close()

if __name__ == '__main__':
    run()