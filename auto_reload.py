from livereload import Server
from app import app  # or your main flask file

app.config["TEMPLATES_AUTO_RELOAD"] = True
app.jinja_env.auto_reload = True


def notify_reload():
    print("🔁 Change detected — Reloading browser...")


if __name__ == "__main__":
    server = Server(app.wsgi_app)

    server.watch("templates/*.html", notify_reload)
    server.watch("templates/**/*.html", notify_reload)
    server.watch("static/*.css", notify_reload)
    server.watch("static/**/*.css", notify_reload)
    server.watch("static/*.js", notify_reload)
    server.watch("static/**/*.js", notify_reload)

    server.serve(
        port=5000,
        host="127.0.0.1",
        debug=True,
        open_url_delay=True,
    )
