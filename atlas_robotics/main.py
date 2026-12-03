# ruff: noqa: I001

"""Run the ATLAS ROBOTICS API with Uvicorn."""

if __name__ == "__main__":
    import os
    import uvicorn

    uvicorn.run(
        "atlas_robotics.api:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        reload=os.getenv("ATLAS_RELOAD", "false").lower() == "true",
    )
