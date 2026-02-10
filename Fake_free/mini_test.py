try:
    print("Importing flask...", flush=True)
    import flask
    print("Importing flask_sqlalchemy...", flush=True)
    import flask_sqlalchemy
    print("Importing flask_login...", flush=True)
    import flask_login
    print("Importing sklearn...", flush=True)
    import sklearn
    print("Importing pandas...", flush=True)
    import pandas
    print("All imports successful!", flush=True)
except Exception as e:
    print(f"Error: {e}", flush=True)
