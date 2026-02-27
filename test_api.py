import requests

try:
    res = requests.post("http://localhost:8000/chat", json={"question": "What percentage of passengers were male?"})
    print(res.json())
except Exception as e:
    print(e)
