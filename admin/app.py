from src.web import create_app
import os

if __name__ == "__main__":
    env = os.environ.get('FLASK_ENV', 'development')
    app = create_app(env=env)
    app.run(debug=True)
