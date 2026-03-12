workers = 3
bind = "0.0.0.0:8000"
module = "app:app"
wsgi_app = "app:app"
accesslog = "-"
errorlog = "-"
