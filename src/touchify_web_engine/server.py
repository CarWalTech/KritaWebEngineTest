from http.server import HTTPServer, BaseHTTPRequestHandler

httpd = HTTPServer(('localhost',8080),Serv)
httpd.serve_forever()