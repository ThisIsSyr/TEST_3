from __future__ import annotations


def mini_fastapi_placeholder() -> str:
    return '''from fastapi import FastAPI
app = FastAPI()
@app.get("/health")
def health():
    return {"ok": True}
'''
