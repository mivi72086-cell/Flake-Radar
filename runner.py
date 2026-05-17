import subprocess
import json
import requests
import sys

API_URL = "http://127.0.0.1:8000/api/report-result"
ANALYZE_URL = "http://127.0.0.1:8000/api/analyze-test"

def run_test_suite():
    print("🚀 Running initial test suite...")
    
    # Run pytest and tell it to output results into a machine-readable JSON file
    result = subprocess.run(
        ["pytest", "dummy_tests.py", "--json-report", "--json-report-file=report.json"],
        capture_output=True,
        text=True
    )
    return result.returncode

def parse_and_process_results():
    try:
        with open("report.json", "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("❌ Error: Test report file not found. Make sure pytest ran successfully.")
        return

    tests = data.get("tests", [])
    
    for test in tests:
        test_name = test.get("nodeid")
        outcome = test.get("outcome").upper() # 'PASSED' or 'FAILED'
        
        error_msg = ""
        if outcome == "FAILED":
            error_msg = test.get("call", {}).get("longrepr", "No traceback available")

        # STEP A: Report the result to our central backend database
        payload = {
            "test_name": test_name,
            "status": outcome,
            "error_message": error_msg[:500]
        }
        
        try:
            requests.post(API_URL, json=payload)
        except requests.exceptions.ConnectionError:
            print("⚠️ Backend API is not running. Start app.py in your other terminal first!")
            return

        # STEP B: If a test failed, check the database to see if it's a known flake
        if outcome == "FAILED":
            print(f"\n❌ Test Failed: {test_name}")
            
            try:
                analysis_response = requests.get(ANALYZE_URL, params={"test_name": test_name}).json()
                verdict = analysis_response.get("verdict")
                fail_rate = analysis_response.get("failure_rate")
                print(f"📊 History Analysis -> Verdict: {verdict} (Failure Rate: {fail_rate})")
            except Exception:
                verdict = "UNKNOWN"
                print("📊 History Analysis -> Failed to fetch background verdict.")

            # STEP C: The Smart Re-run Action
            if verdict == "FLAKY":
                print(f"🔄 [Flake-Radar Detection] '{test_name}' is historically unstable. Triggering automatic healing...")
                
                retry_success = False
                for attempt in range(1, 4):
                    print(f"   ↳ Retry Attempt {attempt}/3...")
                    retry_result = subprocess.run(["pytest", test_name], capture_output=True, text=True)
                    
                    if retry_result.returncode == 0:
                        print(f"   ✅ Test passed on retry {attempt}! Overriding failure status to GREEN.")
                        retry_success = True
                        requests.post(API_URL, json={"test_name": test_name, "status": "PASSED"})
                        break
                
                if not retry_success:
                    print(f"   ❌ Test consistently failed all retries. Marking build as RED.")
            else:
                print(f"🛑 [Hard Bug] '{test_name}' appears to be a genuine code defect or lacks history. Skipping retry.")

if __name__ == "__main__":
    # Ensure required plugin is installed
    try:
        import pytest_jsonreport
    except ImportError:
        print("📥 Installing required pytest plugin...")
        subprocess.run([sys.executable, "-m", "pip", "install", "pytest-json-report"])
        
    run_test_suite()
    parse_and_process_results()