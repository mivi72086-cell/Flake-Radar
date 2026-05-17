from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3

app = FastAPI()
DB_NAME = "test_history.db"

# Initialize SQLite database and create the history table
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            test_name TEXT NOT NULL,
            status TEXT NOT NULL,
            error_message TEXT,
            run_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# Define what data the API expects to receive
class TestResultPayload(BaseModel):
    test_name: str
    status: str
    error_message: str = None

# Endpoint to save test results sent from the CI pipeline
@app.post("/api/report-result")
def report_result(payload: TestResultPayload):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO test_runs (test_name, status, error_message) VALUES (?, ?, ?)",
        (payload.test_name, payload.status, payload.error_message)
    )
    conn.commit()
    conn.close()
    return {"message": "Result recorded successfully"}

# Endpoint to check if a specific failing test is historically flaky
@app.get("/api/analyze-test")
def analyze_test(test_name: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Fetch the last 20 runs of this specific test
    cursor.execute(
        "SELECT status FROM test_runs WHERE test_name = ? ORDER BY run_timestamp DESC LIMIT 20",
        (test_name,)
    )
    runs = cursor.fetchall()
    conn.close()
    
    if not runs:
        return {"test_name": test_name, "verdict": "UNKNOWN", "flake_percentage": 0}
    
    total_runs = len(runs)
    failed_runs = sum(1 for run in runs if run[0] == 'FAILED')
    flake_percentage = (failed_runs / total_runs) * 100

    # If it fails sometimes but passes most of the time, it's flaky
    if 0 < flake_percentage < 50:
        verdict = "FLAKY"
    elif flake_percentage >= 50:
        verdict = "BROKEN_CODE"
    else:
        verdict = "STABLE"

    return {
        "test_name": test_name,
        "verdict": verdict,
        "total_tracked_runs": total_runs,
        "failure_rate": f"{flake_percentage:.1f}%"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)