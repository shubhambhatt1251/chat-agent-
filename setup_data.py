import os
import sys
import random

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)
OUT = os.path.join(DATA_DIR, "titanic.csv")

if os.path.exists(OUT):
    print(f"Dataset already exists at {OUT}")
    sys.exit(0)

import csv

random.seed(42)

COLUMNS = ["PassengerId", "Survived", "Pclass", "Name", "Sex", "Age",
           "SibSp", "Parch", "Ticket", "Fare", "Cabin", "Embarked"]

MALE_FIRST = ["James", "John", "William", "Thomas", "Henry", "Charles", "George",
              "Edward", "Robert", "Joseph", "Arthur", "Albert", "Frederick", "Frank",
              "Samuel", "Patrick", "Michael", "Daniel", "Peter", "Richard", "David",
              "Alfred", "Walter", "Ernest", "Harold", "Karl", "Oscar", "Anton",
              "Olof", "Nils", "Lars", "Erik", "Johan", "Anders", "Ivan", "Luigi",
              "Giuseppe", "Mohamed", "Ali", "Hassan"]
FEMALE_FIRST = ["Mary", "Anna", "Elizabeth", "Margaret", "Catherine", "Alice", "Ellen",
                "Emily", "Sarah", "Jane", "Maria", "Julia", "Agnes", "Bridget",
                "Annie", "Helen", "Johanna", "Elise", "Hulda", "Selma", "Sofia",
                "Kristina", "Lena", "Hilma", "Fatima", "Amelia", "Clara", "Rosa"]
LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Davis", "Wilson",
              "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin", "Lee",
              "White", "Clark", "Lewis", "Walker", "Hall", "Allen", "Young", "King",
              "Wright", "Hill", "Scott", "Green", "Adams", "Nelson", "Carter",
              "Mitchell", "Roberts", "Turner", "Phillips", "Campbell", "Parker",
              "Evans", "Edwards", "Collins", "Stewart", "Murphy", "O'Brien",
              "Kelly", "Sullivan", "Larsson", "Johansson", "Nilsson", "Eriksson",
              "Petersen", "Hansen", "Berg", "Holm", "Lindqvist", "Gustafsson",
              "Palsson", "Andersson", "Rossi", "Ricci", "Romano", "Colombo",
              "Ferrari", "Esposito", "Mueller", "Schmidt", "Fischer", "Weber"]

TITLES_M = ["Mr.", "Master", "Rev.", "Dr.", "Col.", "Major", "Capt."]
TITLES_F = ["Mrs.", "Miss", "Ms.", "Lady", "Mme.", "Mlle."]
TITLE_WEIGHTS_M = [0.75, 0.08, 0.05, 0.05, 0.03, 0.02, 0.02]
TITLE_WEIGHTS_F = [0.45, 0.45, 0.03, 0.03, 0.02, 0.02]

PORTS = ["S", "C", "Q"]
PORT_WEIGHTS = [0.72, 0.19, 0.09]
DECKS = ["A", "B", "C", "D", "E", "F", "G"]

def weighted_choice(choices, weights):
    r = random.random()
    cumulative = 0
    for choice, weight in zip(choices, weights):
        cumulative += weight
        if r <= cumulative:
            return choice
    return choices[-1]

def gen_passenger(pid):
    pclass = weighted_choice([1, 2, 3], [0.25, 0.21, 0.54])
    
    sex = weighted_choice(["male", "female"], [0.65, 0.35])
    if sex == "female":
        surv_rate = {1: 0.97, 2: 0.92, 3: 0.50}[pclass]
    else:
        surv_rate = {1: 0.37, 2: 0.16, 3: 0.14}[pclass]
    survived = 1 if random.random() < surv_rate else 0
    
    if sex == "male":
        first = random.choice(MALE_FIRST)
        title = weighted_choice(TITLES_M, TITLE_WEIGHTS_M)
    else:
        first = random.choice(FEMALE_FIRST)
        title = weighted_choice(TITLES_F, TITLE_WEIGHTS_F)
    last = random.choice(LAST_NAMES)
    name = f"{last}, {title} {first}"
    
    if random.random() < 0.80:
        if title == "Master":
            age = round(random.uniform(0.5, 14), 1)
        elif pclass == 1:
            age = round(random.gauss(40, 12), 1)
        elif pclass == 2:
            age = round(random.gauss(30, 10), 1)
        else:
            age = round(random.gauss(25, 10), 1)
        age = max(0.5, min(80, age))
    else:
        age = ""
    
    sibsp = weighted_choice([0, 1, 2, 3, 4, 5], [0.68, 0.23, 0.03, 0.02, 0.02, 0.02])
    parch = weighted_choice([0, 1, 2, 3, 4, 5], [0.76, 0.12, 0.08, 0.02, 0.01, 0.01])
    
    prefixes = ["", "A/5", "PC", "STON/O", "S.O.C.", "C.A.", "W./C."]
    ticket_prefix = random.choice(prefixes)
    ticket_num = str(random.randint(1000, 999999))
    ticket = f"{ticket_prefix} {ticket_num}".strip() if ticket_prefix else ticket_num
    
    base_fares = {1: 80, 2: 20, 3: 10}
    fare = round(max(0, random.gauss(base_fares[pclass], base_fares[pclass] * 0.5)), 4)
    
    cabin_rate = {1: 0.60, 2: 0.15, 3: 0.05}[pclass]
    if random.random() < cabin_rate:
        deck_idx = max(0, min(6, {1: 0, 2: 3, 3: 5}[pclass] + random.randint(-1, 1)))
        cabin = f"{DECKS[deck_idx]}{random.randint(1, 150)}"
    else:
        cabin = ""
    
    embarked = weighted_choice(PORTS, PORT_WEIGHTS)
    
    return [pid, survived, pclass, name, sex, age, sibsp, parch, ticket, fare, cabin, embarked]

rows = [gen_passenger(pid) for pid in range(1, 892)]

with open(OUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(COLUMNS)
    writer.writerows(rows)

print(f"Created Titanic dataset ({len(rows)} passengers) at {OUT}")
