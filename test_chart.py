import requests
try:
    res = requests.post("http://localhost:8080/chat", json={"question": "Show me a pie chart of survival by gender"})
    if res.status_code != 200:
        print("ERROR:", res.status_code, res.text)
    else:
        print(res.json())
except Exception as e:
    print("EXCEPTION:", e)
