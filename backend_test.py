#!/usr/bin/env python3
"""
Comprehensive Backend Testing for ADHD Task Manager API
Tests all endpoints systematically according to the review request.
"""

import requests
import json
import time
from datetime import datetime
import sys

# Use the external URL from frontend/.env
BASE_URL = "https://adhd-toolkit-2.preview.emergentagent.com/api"

class ADHDTaskManagerTester:
    def __init__(self):
        self.base_url = BASE_URL
        self.session_id = None
        self.task_ids = []
        self.time_entry_ids = []
        self.test_results = []
        
    def log_test(self, test_name, success, details=""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = f"{status} - {test_name}"
        if details:
            result += f": {details}"
        print(result)
        self.test_results.append({
            "test": test_name,
            "success": success,
            "details": details
        })
        
    def test_api_health(self):
        """Test basic API connectivity"""
        try:
            response = requests.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                self.log_test("API Health Check", True, f"Response: {data}")
                return True
            else:
                self.log_test("API Health Check", False, f"Status: {response.status_code}")
                return False
        except Exception as e:
            self.log_test("API Health Check", False, f"Error: {str(e)}")
            return False
    
    def test_session_management(self):
        """Test comprehensive session management"""
        print("\n=== SESSION MANAGEMENT TESTING ===")
        
        # 1. Create a new session
        session_data = {
            "name": "Morning Focus Session",
            "break_duration": 300,
            "work_duration": 1500,
            "pomodoro_enabled": True
        }
        
        try:
            response = requests.post(f"{self.base_url}/sessions", json=session_data)
            if response.status_code == 200:
                session = response.json()
                self.session_id = session["id"]
                self.log_test("Create Session", True, f"Session ID: {self.session_id}")
            else:
                self.log_test("Create Session", False, f"Status: {response.status_code}, Response: {response.text}")
                return False
        except Exception as e:
            self.log_test("Create Session", False, f"Error: {str(e)}")
            return False
        
        # 2. Retrieve all sessions
        try:
            response = requests.get(f"{self.base_url}/sessions")
            if response.status_code == 200:
                sessions = response.json()
                found_session = any(s["id"] == self.session_id for s in sessions)
                self.log_test("Get All Sessions", found_session, f"Found {len(sessions)} sessions")
            else:
                self.log_test("Get All Sessions", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Get All Sessions", False, f"Error: {str(e)}")
        
        # 3. Get specific session details
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}")
            if response.status_code == 200:
                session = response.json()
                name_match = session["name"] == "Morning Focus Session"
                self.log_test("Get Specific Session", name_match, f"Name: {session['name']}")
            else:
                self.log_test("Get Specific Session", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Get Specific Session", False, f"Error: {str(e)}")
        
        # 4. Update session settings
        update_data = {
            "pomodoro_enabled": False,
            "hyperfocus_mode": True,
            "work_duration": 2700,  # 45 minutes
            "break_duration": 600   # 10 minutes
        }
        
        try:
            response = requests.patch(f"{self.base_url}/sessions/{self.session_id}", json=update_data)
            if response.status_code == 200:
                updated_session = response.json()
                settings_correct = (
                    updated_session["pomodoro_enabled"] == False and
                    updated_session["hyperfocus_mode"] == True and
                    updated_session["work_duration"] == 2700 and
                    updated_session["break_duration"] == 600
                )
                self.log_test("Update Session Settings", settings_correct, "All settings updated correctly")
            else:
                self.log_test("Update Session Settings", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Update Session Settings", False, f"Error: {str(e)}")
        
        # 5. Test session pause/resume functionality
        try:
            # Pause session
            pause_data = {"is_paused": True}
            response = requests.patch(f"{self.base_url}/sessions/{self.session_id}", json=pause_data)
            if response.status_code == 200:
                paused_session = response.json()
                pause_success = paused_session["is_paused"] == True
                self.log_test("Pause Session", pause_success, "Session paused")
                
                # Resume session
                resume_data = {"is_paused": False}
                response = requests.patch(f"{self.base_url}/sessions/{self.session_id}", json=resume_data)
                if response.status_code == 200:
                    resumed_session = response.json()
                    resume_success = resumed_session["is_paused"] == False
                    self.log_test("Resume Session", resume_success, "Session resumed")
                else:
                    self.log_test("Resume Session", False, f"Status: {response.status_code}")
            else:
                self.log_test("Pause Session", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Session Pause/Resume", False, f"Error: {str(e)}")
        
        return True
    
    def test_task_management(self):
        """Test comprehensive task management"""
        print("\n=== TASK MANAGEMENT TESTING ===")
        
        if not self.session_id:
            self.log_test("Task Management Setup", False, "No session ID available")
            return False
        
        # Define test tasks
        test_tasks = [
            {
                "title": "Write project proposal",
                "description": "Draft the Q1 project proposal document",
                "timer_type": "stopwatch"
            },
            {
                "title": "Review emails",
                "description": "Process inbox and respond to urgent emails",
                "timer_type": "timer",
                "timer_duration": 900  # 15 minutes
            },
            {
                "title": "Team meeting prep",
                "description": "Prepare agenda and materials for weekly team meeting",
                "timer_type": "stopwatch"
            }
        ]
        
        # 1. Add multiple tasks to the session
        for i, task_data in enumerate(test_tasks):
            try:
                response = requests.post(f"{self.base_url}/sessions/{self.session_id}/tasks", json=task_data)
                if response.status_code == 200:
                    task = response.json()
                    self.task_ids.append(task["id"])
                    self.log_test(f"Create Task {i+1}", True, f"'{task['title']}' - ID: {task['id']}")
                else:
                    self.log_test(f"Create Task {i+1}", False, f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_test(f"Create Task {i+1}", False, f"Error: {str(e)}")
        
        # 2. Retrieve session tasks
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}/tasks")
            if response.status_code == 200:
                tasks = response.json()
                task_count_correct = len(tasks) == len(test_tasks)
                self.log_test("Retrieve Session Tasks", task_count_correct, f"Retrieved {len(tasks)} tasks")
                
                # Verify task details
                for task in tasks:
                    original_task = next((t for t in test_tasks if t["title"] == task["title"]), None)
                    if original_task:
                        details_match = (
                            task["description"] == original_task["description"] and
                            task["timer_type"] == original_task["timer_type"]
                        )
                        self.log_test(f"Task Details - {task['title']}", details_match, "All details match")
            else:
                self.log_test("Retrieve Session Tasks", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Retrieve Session Tasks", False, f"Error: {str(e)}")
        
        # 3. Update task details
        if self.task_ids:
            update_data = {
                "title": "Write project proposal - UPDATED",
                "description": "Draft the Q1 project proposal document with budget analysis",
                "timer_duration": 1800  # 30 minutes
            }
            
            try:
                response = requests.patch(f"{self.base_url}/tasks/{self.task_ids[0]}", json=update_data)
                if response.status_code == 200:
                    updated_task = response.json()
                    update_success = (
                        updated_task["title"] == update_data["title"] and
                        updated_task["description"] == update_data["description"] and
                        updated_task["timer_duration"] == update_data["timer_duration"]
                    )
                    self.log_test("Update Task Details", update_success, "Task updated successfully")
                else:
                    self.log_test("Update Task Details", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test("Update Task Details", False, f"Error: {str(e)}")
        
        # 4. Test task completion workflow
        if self.task_ids:
            completion_data = {"is_completed": True}
            
            try:
                response = requests.patch(f"{self.base_url}/tasks/{self.task_ids[1]}", json=completion_data)
                if response.status_code == 200:
                    completed_task = response.json()
                    completion_success = (
                        completed_task["is_completed"] == True and
                        completed_task["completed_at"] is not None
                    )
                    self.log_test("Task Completion", completion_success, "Task marked as completed with timestamp")
                else:
                    self.log_test("Task Completion", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test("Task Completion", False, f"Error: {str(e)}")
        
        return True
    
    def test_time_tracking(self):
        """Test comprehensive time tracking"""
        print("\n=== TIME TRACKING TESTING ===")
        
        if not self.session_id or not self.task_ids:
            self.log_test("Time Tracking Setup", False, "Missing session ID or task IDs")
            return False
        
        # 1. Create time entries for tasks
        for i, task_id in enumerate(self.task_ids[:2]):  # Test with first 2 tasks
            try:
                # Create time entry
                response = requests.post(
                    f"{self.base_url}/time-entries",
                    params={
                        "session_id": self.session_id,
                        "task_id": task_id,
                        "timer_type": "stopwatch"
                    }
                )
                
                if response.status_code == 200:
                    time_entry = response.json()
                    self.time_entry_ids.append(time_entry["id"])
                    self.log_test(f"Create Time Entry {i+1}", True, f"Entry ID: {time_entry['id']}")
                    
                    # Wait a moment to simulate work time
                    time.sleep(2)
                    
                else:
                    self.log_test(f"Create Time Entry {i+1}", False, f"Status: {response.status_code}, Response: {response.text}")
            except Exception as e:
                self.log_test(f"Create Time Entry {i+1}", False, f"Error: {str(e)}")
        
        # 2. End time entries and verify duration calculation
        for i, entry_id in enumerate(self.time_entry_ids):
            try:
                response = requests.patch(f"{self.base_url}/time-entries/{entry_id}")
                if response.status_code == 200:
                    result = response.json()
                    duration_valid = result["duration"] >= 2  # Should be at least 2 seconds
                    self.log_test(f"End Time Entry {i+1}", duration_valid, f"Duration: {result['duration']} seconds")
                else:
                    self.log_test(f"End Time Entry {i+1}", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test(f"End Time Entry {i+1}", False, f"Error: {str(e)}")
        
        # 3. Test time accumulation on tasks
        if self.task_ids:
            try:
                response = requests.get(f"{self.base_url}/tasks/{self.task_ids[0]}")
                if response.status_code == 200:
                    task = response.json()
                    time_accumulated = task["time_spent"] > 0
                    self.log_test("Time Accumulation", time_accumulated, f"Task time_spent: {task['time_spent']} seconds")
                else:
                    self.log_test("Time Accumulation", False, f"Status: {response.status_code}")
            except Exception as e:
                self.log_test("Time Accumulation", False, f"Error: {str(e)}")
        
        # 4. Get session time entries
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}/time-entries")
            if response.status_code == 200:
                entries = response.json()
                entries_found = len(entries) >= len(self.time_entry_ids)
                self.log_test("Get Session Time Entries", entries_found, f"Found {len(entries)} time entries")
            else:
                self.log_test("Get Session Time Entries", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Get Session Time Entries", False, f"Error: {str(e)}")
        
        return True
    
    def test_dashboard_and_export(self):
        """Test dashboard and export functionality"""
        print("\n=== DASHBOARD & EXPORT TESTING ===")
        
        if not self.session_id:
            self.log_test("Dashboard/Export Setup", False, "No session ID available")
            return False
        
        # 1. Get session dashboard with statistics
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}/dashboard")
            if response.status_code == 200:
                dashboard = response.json()
                
                # Verify dashboard structure and data
                required_fields = ["session", "total_tasks", "completed_tasks", "remaining_tasks", "total_time", "tasks", "time_entries"]
                fields_present = all(field in dashboard for field in required_fields)
                
                # Verify statistics make sense
                stats_valid = (
                    dashboard["total_tasks"] >= 0 and
                    dashboard["completed_tasks"] >= 0 and
                    dashboard["remaining_tasks"] >= 0 and
                    dashboard["total_tasks"] == dashboard["completed_tasks"] + dashboard["remaining_tasks"]
                )
                
                success = fields_present and stats_valid
                details = f"Tasks: {dashboard['total_tasks']}, Completed: {dashboard['completed_tasks']}, Time: {dashboard['total_time']}s"
                self.log_test("Session Dashboard", success, details)
            else:
                self.log_test("Session Dashboard", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Session Dashboard", False, f"Error: {str(e)}")
        
        # 2. Test export functionality
        try:
            response = requests.get(f"{self.base_url}/sessions/{self.session_id}/export")
            if response.status_code == 200:
                export_data = response.json()
                
                # Verify export structure
                required_fields = ["session_name", "total_tasks", "completed_tasks", "total_time", "csv_data"]
                fields_present = all(field in export_data for field in required_fields)
                
                # Verify CSV data is present and valid
                csv_valid = (
                    export_data["csv_data"] and
                    "Task,Description,Timer Type,Status" in export_data["csv_data"]
                )
                
                success = fields_present and csv_valid
                details = f"Session: {export_data['session_name']}, CSV length: {len(export_data['csv_data'])} chars"
                self.log_test("Export Functionality", success, details)
                
                # Verify completed task reporting
                completed_in_export = export_data["completed_tasks"]
                self.log_test("Completed Task Reporting", completed_in_export >= 0, f"Completed tasks: {completed_in_export}")
                
            else:
                self.log_test("Export Functionality", False, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Export Functionality", False, f"Error: {str(e)}")
        
        return True
    
    def test_error_handling(self):
        """Test error handling with invalid requests"""
        print("\n=== ERROR HANDLING TESTING ===")
        
        # 1. Test with non-existent session ID
        fake_session_id = "non-existent-session-id"
        try:
            response = requests.get(f"{self.base_url}/sessions/{fake_session_id}")
            error_handled = response.status_code == 404
            self.log_test("Non-existent Session ID", error_handled, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Non-existent Session ID", False, f"Error: {str(e)}")
        
        # 2. Test with non-existent task ID
        fake_task_id = "non-existent-task-id"
        try:
            response = requests.get(f"{self.base_url}/tasks/{fake_task_id}")
            error_handled = response.status_code == 404
            self.log_test("Non-existent Task ID", error_handled, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Non-existent Task ID", False, f"Error: {str(e)}")
        
        # 3. Test malformed session creation request
        try:
            malformed_data = {"invalid_field": "invalid_value"}
            response = requests.post(f"{self.base_url}/sessions", json=malformed_data)
            # Should fail due to missing required 'name' field
            error_handled = response.status_code in [400, 422]  # Bad Request or Unprocessable Entity
            self.log_test("Malformed Session Request", error_handled, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Malformed Session Request", False, f"Error: {str(e)}")
        
        # 4. Test creating task for non-existent session
        try:
            task_data = {"title": "Test Task", "timer_type": "stopwatch"}
            response = requests.post(f"{self.base_url}/sessions/{fake_session_id}/tasks", json=task_data)
            error_handled = response.status_code == 404
            self.log_test("Task for Non-existent Session", error_handled, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Task for Non-existent Session", False, f"Error: {str(e)}")
        
        # 5. Test ending non-existent time entry
        fake_entry_id = "non-existent-entry-id"
        try:
            response = requests.patch(f"{self.base_url}/time-entries/{fake_entry_id}")
            error_handled = response.status_code == 404
            self.log_test("Non-existent Time Entry", error_handled, f"Status: {response.status_code}")
        except Exception as e:
            self.log_test("Non-existent Time Entry", False, f"Error: {str(e)}")
        
        return True
    
    def run_all_tests(self):
        """Run all tests in sequence"""
        print("🚀 Starting ADHD Task Manager Backend API Testing")
        print(f"🔗 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Test API health first
        if not self.test_api_health():
            print("❌ API is not accessible. Stopping tests.")
            return False
        
        # Run all test suites
        self.test_session_management()
        self.test_task_management()
        self.test_time_tracking()
        self.test_dashboard_and_export()
        self.test_error_handling()
        
        # Summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\n🔍 FAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"  ❌ {result['test']}: {result['details']}")
        
        print("\n🎯 ADHD WORKFLOW VERIFICATION:")
        workflow_steps = [
            "Session Creation",
            "Task Addition", 
            "Time Tracking",
            "Task Completion",
            "Dashboard Statistics",
            "Export Generation"
        ]
        
        for step in workflow_steps:
            step_tests = [r for r in self.test_results if step.lower() in r["test"].lower()]
            if step_tests:
                step_success = all(r["success"] for r in step_tests)
                status = "✅" if step_success else "❌"
                print(f"  {status} {step}")
        
        return failed_tests == 0

if __name__ == "__main__":
    tester = ADHDTaskManagerTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)