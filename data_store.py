from datetime import datetime

# Stores entry events
entry_logs = []

def log_entry(count, gate):

    entry_logs.append({
        "timestamp": datetime.utcnow(),
        "count": count,
        "gate": gate
    })