"""Run the ATLAS ROBOTICS API with Uvicorn."""

import os


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "atlas_robotics.api:app",
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "8000")),
        reload=os.getenv("ATLAS_RELOAD", "false").lower() == "true",
    )
