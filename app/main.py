from fastapi import FastAPI

app = FastAPI(title="OnCall Incident API", version="0.1.0")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "oncall-api"}