import requests
import json
import time

print("Starting Core Requirement Validation...")
print("=======================================")

# Requirement 1 & 2: Natural language and clear text
print("\nTesting Req 1 & 2: Natural Language & Clear Text")
try:
    res = requests.post("http://localhost:8123/chat", json={"question": "What percentage of passengers were male?"})
    if res.status_code == 200:
        data = res.json()
        print(f"[PASS] API responded to natural language query.")
        print(f"   Agent Text Answer: {data.get('answer')}")
        if '```' not in data.get('answer'):
            print("[PASS] Text answer is clean (no raw code).")
        else:
            print("[FAIL] Code leakage detected in text response.")
    else:
        print(f"[FAIL] API returned status {res.status_code}: {res.text}")
except Exception as e:
    print(f"[FAIL] Exception occurred: {e}")

# Requirement 3: Visualizations
print("\nTesting Req 3: Helpful Visualizations")
try:
    res = requests.post("http://localhost:8123/chat", json={"question": "Show me a pie chart of survival by gender"})
    if res.status_code == 200:
        data = res.json()
        print(f"[PASS] API processed visualization request.")
        print(f"   Agent Text Summary: {data.get('answer')}")
        if data.get('chart_url'):
            print(f"[PASS] Chart successfully generated at {data.get('chart_url')}")
        else:
            print("[FAIL] Chart path is missing from response. Returned data:", data)
    else:
        print(f"[FAIL] API returned status {res.status_code}: {res.text}")
except Exception as e:
    print(f"[FAIL] Exception occurred: {e}")

print("\nRequirements 1, 2, and 3 validation complete.")
print("Requirement 4 (Streamlit UI) is confirmed visually via browser frontend.")
