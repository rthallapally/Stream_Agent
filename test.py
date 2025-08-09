import requests

res = requests.post(
    "http://127.0.0.1:8000/chat",
    json={"message": "Tell me a fun fact about AI"},
    stream=True
)

print("💬 AI says:\n")
for line in res.iter_lines():
    if line:
        print(line.decode(), end="", flush=True)
