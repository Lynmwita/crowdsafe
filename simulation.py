import sys
sys.path.append('.')

from data_store import log_entry
from risk_engine import allocate_to_zones


def simulate_normal_flow():
    
    for _ in range(5):
        log_entry(50, "A")
        allocate_to_zones(50)


def simulate_surge():

    for _ in range(5):
        log_entry(200, "A")
        allocate_to_zones(200)