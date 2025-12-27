# Restart Instructions

If the server is already running and needs to be restarted:

1. Find the process on port 5000:
```bash
lsof -ti:5000
```

2. Stop the process (replace PID with the process number):
```bash
kill <PID>
```

Or simply stop the process with `Ctrl+C` in the terminal where it's running.

3. Restart the server:
```bash
./run.sh
```

Or if the virtual environment is already activated:
```bash
python webhook_sender.py
```

4. Open browser:
- http://127.0.0.1:5000
- or http://localhost:5000
