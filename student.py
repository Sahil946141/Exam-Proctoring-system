# student.py (Integrated with Online Exam System) - UPDATED WITH DISTRIBUTED DATABASE
import xmlrpc.client
from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.client import ServerProxy
import random
import time

# ===== EXPERIMENT 8: Distributed Database Client =====
class StudentDatabaseClient:
    def __init__(self):
        self.database_nodes = [
            "http://localhost:9100",  # Node-1
            "http://localhost:9101",  # Node-2
            "http://localhost:9102"   # Node-3
        ]
    
    def view_my_marks(self, roll_number):
        """View student marks from any available database node"""
        print(f"\n🔍 Searching for your marks ({roll_number})...")
        
        for i, node_url in enumerate(self.database_nodes):
            try:
                node = ServerProxy(node_url)
                student_data = node.get_student(roll_number)
                if student_data:
                    print(f"\n🎯 Found your data in Database Node-{i+1}:")
                    print(f"   Roll Number: {student_data['roll_number']}")
                    print(f"   Name: {student_data['name']}")
                    print(f"   ISA Marks: {student_data['ISA']}")
                    print(f"   MSE Marks: {student_data['MSE']}")
                    print(f"   ESE Marks: {student_data['ESE']}")
                    print(f"   Total Marks: {student_data['total']}")
                    print(f"   Last Updated: {student_data['last_updated']}")
                    print(f"   Updated By: {student_data['updated_by']}")
                    return student_data
            except Exception as e:
                print(f"   Database Node-{i+1}: ✗ Unreachable")
        
        print(f"\n❌ Your data ({roll_number}) not found in any database")
        return None

# ===== EXPERIMENT 7: Load Balancing Client =====
class StudentLoadBalancerClient:
    def __init__(self):
        self.load_balancer_url = "http://localhost:9005"
    
    def submit_request(self, student_data):
        """Submit request through load balancer"""
        try:
            lb_proxy = ServerProxy(self.load_balancer_url)
            result = lb_proxy.process_request(student_data, "round_robin")
            print(f"\n📤 Request submitted via Load Balancer:")
            print(f"   Result: {result}")
            return result
        except Exception as e:
            print(f"❌ Failed to submit request: {e}")
            return None

# ===== EXPERIMENT 1: Berkeley Clock Synchronization =====
class BerkeleyStudent:
    def __init__(self):
        self.student_time = 0
        self.server_url = "http://localhost:8000"
        self.teacher_url = "http://localhost:8003"
    
    def minutes_to_time_str(self, minutes):
        """Convert minutes to HH:MM format"""
        hours = int(minutes // 60)
        mins = int(minutes % 60)
        return f"{hours:02d}:{mins:02d}"
    
    def set_initial_time(self, hours, minutes):
        """Set student's initial time"""
        self.student_time = hours * 60 + minutes
        print(f"Student time set to: {self.minutes_to_time_str(self.student_time)}")
        return True
    
    def get_time(self):
        """Return student's current time"""
        return self.student_time
    
    def adjust_time(self, adjustment):
        """Adjust student's time (called by server)"""
        old_time = self.student_time
        self.student_time += adjustment
        result = f"Student time adjusted: {self.minutes_to_time_str(old_time)} → {self.minutes_to_time_str(self.student_time)}"
        print(result)
        return result

# ===== EXPERIMENT 6: Online Exam System =====
class StudentExamClient:
    def __init__(self, student_identifier):
        self.student_id = student_identifier
        self.exam_server_url = "http://localhost:9000"
        self.cheating_server_url = "http://localhost:9001"
        self.exam_paper = None
        self.submitted = False
    
    def start_exam(self):
        """Initialize and start exam"""
        try:
            exam_proxy = ServerProxy(self.exam_server_url)
            self.exam_paper = exam_proxy.initialize_exam(self.student_id)
            print(f"\n📝 Exam started for {self.student_id}")
            print("Please answer the following questions:")
            return True
        except Exception as e:
            print(f"Failed to start exam: {e}")
            return False
    
    def take_exam(self):
        """Take the exam interactively"""
        if not self.exam_paper:
            print("Exam not initialized!")
            return
        
        responses = []
        print("\n" + "="*50)
        print("ONLINE EXAM - ANSWER THE QUESTIONS")
        print("="*50)
        
        for i, question in enumerate(self.exam_paper):
            print(f"\nQ{i+1}: {question['question_text']}")
            for choice in question['choices']:
                print(f"   {choice}")
            
            while True:
                answer = input("Your answer (A/B/C/D): ").strip().upper()
                if answer in ['A', 'B', 'C', 'D']:
                    responses.append(answer)
                    break
                else:
                    print("Invalid choice! Please enter A, B, C, or D")
        
        return responses
    
    def submit_exam(self, responses, submission_method="Normal"):
        """Submit exam responses"""
        try:
            exam_proxy = ServerProxy(self.exam_server_url)
            result = exam_proxy.process_submission(self.student_id, responses, submission_method)
            print(f"\n📤 Submission Result: {result}")
            self.submitted = True
            return result
        except Exception as e:
            print(f"Submission failed: {e}")
            return "Submission failed"
    
    def check_score(self):
        """Check exam score"""
        try:
            exam_proxy = ServerProxy(self.exam_server_url)
            score = exam_proxy.retrieve_score(self.student_id)
            if score != "Pending release":
                print(f"\n🎉 Your Score: {score}/10")
            else:
                print(f"\n⏳ Score Status: {score}")
            return score
        except Exception as e:
            print(f"Failed to check score: {e}")
            return "Check failed"

# ===== EXPERIMENT 2: Cheating Detection System =====
class StudentClient:
    def __init__(self, student_id, student_name):
        self.student_id = student_id
        self.student_name = student_name
        self.cheating_server_url = "http://localhost:9001"
        self.terminated = False
    
    def report_cheating_incident(self):
        """Report a cheating incident (simulate cheating detection)"""
        if self.terminated:
            print(f"🚫 {self.student_name} is already terminated from exam.")
            return "already_terminated"
        
        try:
            cheating_proxy = ServerProxy(self.cheating_server_url)
            result = cheating_proxy.report_cheating(self.student_id, self.student_name)
            
            if result == "terminated":
                self.terminated = True
                print(f"🚨 EXAM TERMINATED for {self.student_name}")
            elif result == "warning":
                print(f"⚠️ Warning issued to {self.student_name}")
            
            return result
        except Exception as e:
            print(f"Failed to report incident: {e}")
            return "report_failed"

def start_berkeley_student():
    """Start Berkeley Student Clock"""
    student = BerkeleyStudent()
    
    # Set student's initial time
    try:
        h, m = map(int, input("Enter Student's time (HH MM): ").split())
        student.set_initial_time(h, m)
    except:
        print("Using default time 10:10")
        student.set_initial_time(10, 10)
    
    # Start XML-RPC server
    rpc_server = SimpleXMLRPCServer(("localhost", 8002), allow_none=True)
    rpc_server.register_function(student.get_time, "get_time")
    rpc_server.register_function(student.adjust_time, "adjust_time")
    rpc_server.register_function(student.set_initial_time, "set_initial_time")
    
    print("Berkeley Student Clock running on port 8002")
    print("Ready for synchronization...")
    
    rpc_server.serve_forever()

def main():
    print("="*60)
    print("DISTRIBUTED SYSTEMS - STUDENT INTERFACE")
    print("="*60)
    print("1. Start Berkeley Student Clock")
    print("2. Take Online Exam")
    print("3. View My Marks (Distributed Database)")
    print("4. Submit Request via Load Balancer")
    print("5. Exit")
    
    choice = input("\nSelect option (1-5): ").strip()
    
    if choice == "1":
        start_berkeley_student()
    
    elif choice == "2":
        student_id = input("Enter your Student ID: ").strip()
        student_name = input("Enter your Name: ").strip()
        
        # Initialize exam client
        exam_client = StudentExamClient(student_id)
        cheating_client = StudentClient(student_id, student_name)
        
        # Start exam
        if exam_client.start_exam():
            # Take exam
            responses = exam_client.take_exam()
            
            # Submit exam
            if responses:
                submission_method = input("\nEnter submission method (Normal/Emergency): ").strip() or "Normal"
                exam_client.submit_exam(responses, submission_method)
            
            # Simulate cheating incidents
            print("\n" + "="*50)
            print("CHEATING DETECTION SIMULATION")
            print("="*50)
            print("Simulating cheating incidents...")
            
            # First incident - warning
            print("\n--- First Cheating Incident ---")
            cheating_client.report_cheating_incident()
            
            # Second incident - termination
            print("\n--- Second Cheating Incident ---")
            cheating_client.report_cheating_incident()
            
            # Try to check score
            print("\n" + "="*30)
            print("CHECKING SCORE")
            print("="*30)
            exam_client.check_score()
    
    elif choice == "3":
        # View marks using distributed database
        db_client = StudentDatabaseClient()
        roll_number = input("Enter your Roll Number: ").strip()
        db_client.view_my_marks(roll_number)
    
    elif choice == "4":
        # Submit request via load balancer
        lb_client = StudentLoadBalancerClient()
        student_data = input("Enter your student data (e.g., 'John Doe - Form Submission'): ").strip()
        lb_client.submit_request(student_data)
    
    elif choice == "5":
        print("Goodbye!")
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()