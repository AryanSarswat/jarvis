"""Auth service — FastAPI app."""

from fastapi import FastAPI
from jarvis_common.models import AuthResult, CommonRequestEnvelope

from auth.verifier import verify

app = FastAPI(title="JARVIS Auth Service")


@app.post("/verify", response_model=AuthResult)
async def verify_endpoint(envelope: CommonRequestEnvelope):
    return await verify(envelope)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "auth"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)
