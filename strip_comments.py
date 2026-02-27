import os

files = ['setup_data.py', 'streamlit_app.py', 'frontend/app.py', 'backend/main.py', 'agent/titanic_agent.py']

for f in files:
    path = os.path.join(r"c:\Users\shubh\Downloads\Chat Agent intern\titanic-chat-agent", f)
    if os.path.exists(path):
        with open(path, 'r', encoding='utf-8') as file:
            lines = file.readlines()
        
        with open(path, 'w', encoding='utf-8') as file:
            for line in lines:
                stripped = line.strip()
                if stripped.startswith('#') and not line.startswith('        \'figure.facecolor'):
                    continue
                file.write(line)
        print(f"Cleaned {f}")
    else:
        print(f"Not found: {f}")
