from main import create_app
import sys

if __name__ == '__main__':
    print("Creating app...")
    app = create_app()
    print("App created successfully")
    print("Starting server on port 5000...")
    try:
        app.run(host='0.0.0.0', port=5000, debug=True)
        print("Server started successfully")
    except Exception as e:
        print(f"Error starting server: {e}")
        sys.exit(1)