# Happy Home
## Run locally (Python 3.10+)
    python -m venv .venv
    source .venv/bin/activate      # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py createsuperuser
    DEBUG=1 python manage.py runserver   # PowerShell: $env:DEBUG=1; python manage.py runserver
Open http://127.0.0.1:8000 (admin: /admin/).
## Put on GitHub
Create an empty private repository, then: `git init && git add . && git commit -m v1 && git branch -M main && git remote add origin <URL> && git push -u origin main`
## Host on PythonAnywhere (free)
1. Bash console: `git clone <URL> hh`, `mkvirtualenv hh --python=python3.12`, `cd hh`, `pip install -r requirements.txt`, then `python manage.py migrate`, `createsuperuser`, `collectstatic`.
2. Web tab: new app, manual configuration, same Python version; virtualenv `hh`.
3. WSGI file: add `import sys; sys.path.insert(0,'/home/USER/hh')` then `from hh.wsgi import application`.
4. Static files: `/static/` -> `/home/USER/hh/static`, `/media/` -> `/home/USER/hh/media`. Reload. Renew monthly. A private repository needs a GitHub access token to clone.
Back up db.sqlite3 and media/. Uploaded images are reachable by anyone who knows their link.
## Use
Admin creates user accounts in /admin/. Log in, create a home, add members. Add persons, categories (set a parent for a subcategory), goals, a scenario (planned or actual), revenues and needs. Drag a revenue onto a need to save money for it. Click an item to edit or delete (delete only hides). Compare shows every scenario, one row per currency.
## Tests and method
`python manage.py test`. See docs/PROCESS.md for the method and remaining backlog. The diagrams and specification in docs/ describe the stage 1 design.
