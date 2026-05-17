import pytest
import random
import requests

# 1. A perfectly healthy test that always passes
def test_user_profile_loading():
    user_status = "active"
    assert user_status == "active"

# 2. A broken test that represents a real code bug (always fails)
def test_payment_gateway_integration():
    calculated_total = 100 + 50
    expected_total = 200 # Incorrect logic simulation
    assert calculated_total == expected_total

# 3. THE FLAKY TEST: Simulates a flaky network or a slow database
def test_analytics_dashboard_api():
    # Generates a random number between 0 and 1
    # 20% of the time, it will be less than 0.2, causing a "ghost" failure
    if random.random() < 0.20:
        raise ConnectionError("Database timed out. Connection dropped.")
    
    response_code = 200
    assert response_code == 200