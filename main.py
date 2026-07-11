import uvicorn # uvicorn is a web server


if __name__ == "__main__":
    uvicorn.run("app.app:app", host="0.0.0.0", port=8000, reload=True) # server is running the app variable under app file under app folder 