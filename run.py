"""Start the Academy:  python run.py   (then open http://localhost:8000)

Options:  python run.py --demo     also load a demo course, teacher and student
          python run.py --port 9000
"""
import argparse
import os

import uvicorn

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--host", default=os.getenv("HOST", "0.0.0.0" if os.getenv("PORT") else "127.0.0.1"))
    p.add_argument("--port", type=int, default=int(os.getenv("PORT", "8000")))
    p.add_argument("--demo", action="store_true", help="load demo content on start")
    p.add_argument("--reload", action="store_true")
    a = p.parse_args()
    if a.demo:
        from app.seed import seed_demo
        seed_demo()
    uvicorn.run("app.main:app", host=a.host, port=a.port, reload=a.reload, proxy_headers=True)
