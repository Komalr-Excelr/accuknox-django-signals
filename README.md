# AccuKnox Django Trainee Assignment

A Django project demonstrating Django Signals behavior and Custom Python Classes.

---

## 👩‍💻 Submitted By

| Field | Details |
|-------|---------|
| **Name** | Komal R |
| **Role** | Django Trainee |
| **Company** | AccuKnox |

---

## 📁 Project Structure

```
accuknox_project/
│
├── accuknox_project/          # Project settings & root URLs
│   ├── settings.py
│   └── urls.py
│
├── signals_demo/              # Django Signals (Q1, Q2, Q3)
│   ├── models.py              # Order model
│   ├── signals.py             # Signal handlers for all 3 questions
│   ├── views.py               # Demo views with live proof
│   └── urls.py
│
├── custom_classes/            # Python Custom Class (Rectangle)
│   ├── rectangle.py           # Rectangle class with __iter__
│   └── management/
│       └── commands/
│           └── demo_rectangle.py   # Management command to test it
│
├── manage.py
└── README.md
```

---

## ⚙️ Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/Komalr-Excelr/accuknox-django-signals.git
cd accuknox-django-signals
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install django
```

### 4. Run Migrations
```bash
python manage.py migrate
```

### 5. Start the Server
```bash
python manage.py runserver
```

---

## 🔔 Topic 1 — Django Signals

### Question 1: Are Django Signals Synchronous or Asynchronous?

**Answer: Synchronous**

Django signals run synchronously by default. The caller is **blocked** until all signal handlers finish executing.

**Proof:**
The signal handler sleeps for 2 seconds. The view measures time before and after `save()`. The elapsed time comes back ≥ 2s, proving the caller waited.

```python
@receiver(post_save, sender=Order)
def slow_signal_handler(sender, instance, created, **kwargs):
    time.sleep(2)   # caller is blocked here for 2 seconds
```

**Live Demo:** http://127.0.0.1:8000/signals/q1/

**Expected Output:**
```
[caller] BEFORE save()
[signal] handler START  – sleeping 2s
[signal] handler FINISH – done sleeping
[caller] AFTER  save()  – elapsed: 2.02s

✅ SYNCHRONOUS – caller waited ≥ 2s (signal's sleep blocked it).
```

---

### Question 2: Do Django Signals Run in the Same Thread as the Caller?

**Answer: Yes**

Django signals are dispatched in-process and in the same thread. No thread pool or background queue is involved.

**Proof:**
The view stores the current thread ID before calling `save()`. The signal handler captures its own thread ID. Both IDs are identical.

```python
@receiver(post_save, sender=Order)
def thread_check_handler(sender, instance, created, **kwargs):
    handler_tid = threading.current_thread().ident
    same = (handler_tid == CALLER_THREAD_ID)   # always True
```

**Live Demo:** http://127.0.0.1:8000/signals/q2/

**Expected Output:**
```
[caller] thread id before save(): 7300
[signal] handler thread id : 7300
[caller] caller  thread id : 7300
  → same thread? True

✅ SAME THREAD – both idents match.
```

---

### Question 3: Do Django Signals Run in the Same Database Transaction as the Caller?

**Answer: Yes**

`post_save` fires while Django is still inside the active database transaction. Any DB operation in the handler is part of the same transaction and will be rolled back if the transaction fails.

**Proof:**
The view wraps `save()` inside `transaction.atomic()` and then deliberately raises an exception to force a rollback. The signal runs and logs that it saved — but after rollback, the row count returns to 0.

```python
try:
    with transaction.atomic():
        Order.objects.create(name="q3_test")  # signal fires here
        raise ForcedRollback()                # rollback!
except ForcedRollback:
    pass

# Row count = 0 → signal's write was in the same transaction
```

**Live Demo:** http://127.0.0.1:8000/signals/q3/

**Expected Output:**
```
[caller] opened atomic block
[signal] ran inside post_save – same transaction as the caller
[caller] about to raise → rolling back transaction
[caller] caught rollback exception – transaction rolled back
[check]  rows before experiment : 0
[check]  rows after  rollback   : 0
[check]  net new rows           : 0  (expect 0)

✅ SAME TRANSACTION – signal's DB writes were rolled back with the caller's transaction.
```

---

## 🔷 Topic 2 — Custom Classes in Python

### Rectangle Class

A `Rectangle` class that supports iteration, yielding length first then width as dictionaries.

**Requirements Met:**
- ✅ Initialized with `length: int` and `width: int`
- ✅ Supports iteration using `__iter__`
- ✅ Yields `{'length': value}` then `{'width': value}`

**Code** (`custom_classes/rectangle.py`):
```python
class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}
```

**Usage:**
```python
rect = Rectangle(10, 5)
for item in rect:
    print(item)
```

**Output:**
```
{'length': 10}
{'width': 5}
```

**Run the demo:**
```bash
python manage.py demo_rectangle
```

---

## 🌐 API Endpoints

| URL | Description |
|-----|-------------|
| `/signals/q1/` | Proves signals are synchronous (2s delay) |
| `/signals/q2/` | Proves signals run in the same thread |
| `/signals/q3/` | Proves signals run in the same transaction |

---

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **Framework:** Django 4.x
- **Database:** SQLite3
