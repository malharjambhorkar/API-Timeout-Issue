import uvicorn

if __name__ == "__main__":
    print("\n========================================\n API Timeout & Resilience Tester\n========================================\n\nServer running at:\n\nhttp://localhost:8000\n\nOpen the URL in your browser.\n\nPress CTRL+C to stop.\n")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=False)
