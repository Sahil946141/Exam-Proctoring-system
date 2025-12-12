# teacher.py (Integrated with Online Exam System)
import xmlrpc.client
from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.client import ServerProxy
import time
import random
import openpyxl
import os
from openpyxl import Workbook

# ===== EXPERIMENT 7: Load Balancing Monitor =====
class LoadBalancingMonitor:
    def __init__(self):
        self.load_balancer_url = "http://localhost:9005"
        self.backend_servers = [
            "http://localhost:9010",
            "http://localhost:9011", 
            "http://localhost:9012"
        ]
    
    def monitor_system(self):
        """Monitor load balancing system and backend servers"""
        print("\n" + "="*50)
        print("LOAD BALANCING MONITOR")
        print("="*50)
        
        # Get load balancer statistics
        try:
            lb_proxy = ServerProxy(self.load_balancer_url)
            stats = lb_proxy.get_server_stats()
            
            print("\nLOAD BALANCER STATISTICS:")
            print("-" * 30)
            for server, data in stats.items():
                status = "✓ ACTIVE" if data["active"] else "✗ INACTIVE"
                print(f"  {server}: {status} | Requests: {data['requests']}")
        except Exception as e:
            print(f"Could not connect to load balancer: {e}")
        
        # Check backend servers directly
        print("\nBACKEND SERVER STATUS:")
        print("-" * 25)
        for server_url in self.backend_servers:
            try:
                proxy = ServerProxy(server_url)
                health = proxy.health_check()
                server_stats = proxy.get_stats()
                print(f"✓ {server_url} - {health}")
                print(f"  Requests processed: {server_stats['total_requests']}")
                print(f"  Avg processing time: {server_stats['average_time']:.2f}s")
            except Exception as e:
                print(f"✗ {server_url} - Unreachable: {e}")

# ===== EXPERIMENT 1: Berkeley Clock Synchronization =====
class BerkeleyTeacher:
    def __init__(self):
        self.teacher_time = 0
    
    def minutes_to_time_str(self, minutes):
        """Convert minutes to HH:MM format"""
        hours = int(minutes // 60)
        mins = int(minutes % 60)
        return f"{hours:02d}:{mins:02d}"
    
    def set_initial_time(self, hours, minutes):
        """Set teacher's initial time"""
        self.teacher_time = hours * 60 + minutes
        print(f"Teacher time set to: {self.minutes_to_time_str(self.teacher_time)}")
        return True
    
    def get_time(self):
        """Return teacher's current time"""
        return int(self.teacher_time)
    
    def adjust_time(self, adjustment):
        """Adjust teacher's time based on server instruction"""
        old_time = self.teacher_time
        self.teacher_time += int(adjustment)
        
        print(f"[Teacher] Time adjusted by {int(adjustment):+d} minutes")
        print(f"[Teacher] {self.minutes_to_time_str(old_time)} → {self.minutes_to_time_str(self.teacher_time)}")
        
        return f"Adjusted by {int(adjustment):+d} min. New time: {self.minutes_to_time_str(self.teacher_time)}"

# ===== EXPERIMENT 2: Cheating Detection System =====
class CheatingDetectionTeacher:
    def __init__(self):
        self.incidents = []
    
    def record_incident(self, student_id, student_name, action):
        """Record cheating incident from proctoring system"""
        incident = {
            "student_id": student_id,
            "student_name": student_name,
            "action": action,
            "timestamp": time.strftime('%H:%M:%S')
        }
        self.incidents.append(incident)
        
        if action == "warning":
            print(f"\n🚨 FIRST OFFENSE: {student_name} ({student_id})")
            print("   Action: Warning issued")
        elif action == "terminate":
            print(f"\n🚨🚨 SECOND OFFENSE: {student_name} ({student_id})")
            print("   Action: EXAM TERMINATED")
        
        return f"Incident recorded: {action} for {student_name}"
    
    def get_incidents(self):
        """Get all cheating incidents"""
        return self.incidents

# ===== EXPERIMENT 3: Mutual Exclusion (Ricart-Agrawala Algorithm) =====
class MutualExclusionTeacher:
    def __init__(self, teacher_id, port, initial_clock):
        self.MY_ID = teacher_id
        self.MY_PORT = port
        self.PEERS = {
            "student1": "http://localhost:8001",
            "student2": "http://localhost:8003"
        }
        self.clock = initial_clock
        self.requesting_cs = False
        self.deferred_replies = []
        self.reply_count = 0
        self.my_request_time = None
        self.EXCEL_FILE = "student_marks.xlsx"
    
    def update_student_marks(self, student_name, new_marks):
        """Update student marks in the Excel file"""
        try:
            wb = openpyxl.load_workbook(self.EXCEL_FILE)
            ws = wb.active
            
            for row in range(2, ws.max_row + 1):
                if ws[f'A{row}'].value == student_name:
                    old_marks = ws[f'B{row}'].value
                    ws[f'B{row}'] = new_marks
                    ws[f'C{row}'] = self.MY_ID
                    wb.save(self.EXCEL_FILE)
                    print(f"[{self.MY_ID}] Updated {student_name}'s marks from {old_marks} to {new_marks}")
                    return True
            
            new_row = ws.max_row + 1
            ws[f'A{new_row}'] = student_name
            ws[f'B{new_row}'] = new_marks
            ws[f'C{new_row}'] = self.MY_ID
            wb.save(self.EXCEL_FILE)
            print(f"[{self.MY_ID}] Added new student {student_name} with marks {new_marks}")
            return True
            
        except Exception as e:
            print(f"[{self.MY_ID}] Error updating Excel file: {e}")
            return False
    
    def read_student_marks(self):
        """Read all student marks from Excel file"""
        try:
            wb = openpyxl.load_workbook(self.EXCEL_FILE)
            ws = wb.active
            
            marks_data = []
            for row in range(2, ws.max_row + 1):
                name = ws[f'A{row}'].value
                marks = ws[f'B{row}'].value
                updated_by = ws[f'C{row}'].value
                if name and marks is not None:
                    marks_data.append((name, marks, updated_by))
            
            return marks_data
        except Exception as e:
            print(f"[{self.MY_ID}] Error reading Excel file: {e}")
            return []
    
    def increment_clock(self, received=None):
        if received is not None:
            self.clock = max(self.clock, received) + 1
        else:
            self.clock += 1
    
    def request_cs(self, student_name=None, new_marks=None):
        """Request critical section"""
        self.increment_clock()
        self.my_request_time = self.clock
        self.requesting_cs = True
        self.reply_count = 0
        print(f"\n[{self.MY_ID}] Requesting CS at time {self.clock}")
        
        # Send request to all peers
        for peer_id, peer_url in self.PEERS.items():
            try:
                peer = ServerProxy(peer_url)
                peer.receive_request(self.MY_ID, self.clock)
                print(f"[{self.MY_ID}] Sent REQUEST to {peer_id} at time {self.clock}")
            except Exception as e:
                print(f"[{self.MY_ID}] Could not contact {peer_id}: {e}")

        # Wait for all replies
        while self.reply_count < len(self.PEERS):
            time.sleep(0.1)
        
        print(f"[{self.MY_ID}] All OKs received. Entering CS at time {self.clock}")
        
        # Critical Section: Update Excel file
        if student_name and new_marks is not None:
            print(f"[{self.MY_ID}] In critical section - updating {student_name}'s marks to {new_marks}")
            self.update_student_marks(student_name, new_marks)
        else:
            print(f"[{self.MY_ID}] In critical section - reading marks")
            marks = self.read_student_marks()
            for name, mark, updated_by in marks:
                print(f"  {name}: {mark} (updated by {updated_by})")
        
        time.sleep(2)  # Simulate CS work
        print(f"[{self.MY_ID}] Leaving CS at time {self.clock}")
        
        # Exit protocol: Send OK to deferred requests
        self.requesting_cs = False
        while self.deferred_replies:
            peer_id = self.deferred_replies.pop(0)
            try:
                peer = ServerProxy(self.PEERS[peer_id])
                peer.receive_reply(self.MY_ID, self.clock)
                print(f"[{self.MY_ID}] Sent deferred OK to {peer_id}")
            except Exception as e:
                print(f"[{self.MY_ID}] Could not send deferred OK to {peer_id}: {e}")
    
    def receive_request(self, sender_id, sender_time):
        """Handle incoming request from another node"""
        self.increment_clock(sender_time)
        print(f"[{self.MY_ID}] Received REQUEST from {sender_id} at time {sender_time}, my clock {self.clock}")
        
        # Reply immediately if not requesting CS or if sender has higher priority
        if (not self.requesting_cs or 
            (self.my_request_time is None) or
            (self.my_request_time > sender_time) or 
            (self.my_request_time == sender_time and self.MY_ID > sender_id)):
            try:
                peer = ServerProxy(self.PEERS[sender_id])
                peer.receive_reply(self.MY_ID, self.clock)
                print(f"[{self.MY_ID}] Sent OK to {sender_id}")
            except Exception as e:
                print(f"[{self.MY_ID}] Could not send OK to {sender_id}: {e}")
        else:
            self.deferred_replies.append(sender_id)
            print(f"[{self.MY_ID}] Deferred OK to {sender_id} (added to queue)")
    
    def receive_reply(self, sender_id, sender_time):
        """Handle incoming reply from another node"""
        self.increment_clock(sender_time)
        self.reply_count += 1
        print(f"[{self.MY_ID}] Received OK from {sender_id} at time {sender_time}, my clock {self.clock}")
    
    def start_server(self):
        """Start the RPC server"""
        server = SimpleXMLRPCServer(("0.0.0.0", self.MY_PORT), allow_none=True, logRequests=False)
        server.register_function(self.receive_request, "receive_request")
        server.register_function(self.receive_reply, "receive_reply")
        server.register_function(self.update_student_marks, "update_student_marks")
        server.register_function(self.read_student_marks, "read_student_marks")
        print(f"[{self.MY_ID}] RPC server running on port {self.MY_PORT}...")
        server.serve_forever()

# ===== EXPERIMENT 6: Online Exam System =====
class ExamController:
    def __init__(self):
        self.SERVER_ENDPOINT = "http://localhost:9000"
    
    def manage_examination(self):
        server_connection = ServerProxy(self.SERVER_ENDPOINT)
        
        print("\n" + "="*60)
        print("EXAMINATION CONTROL PANEL")
        print("="*60)
        
        while True:
            print("\nOptions:")
            print("1. Check student status")
            print("2. Publish results")
            print("3. View complete status")
            print("4. Return to main menu")
            
            choice = input("\nEnter choice (1-4): ").strip()
            
            if choice == "1":
                student_id = input("Enter student ID: ").strip()
                status = server_connection.check_student_status(student_id)
                print(f"Status of {student_id}: {status}")
                
            elif choice == "2":
                student_id = input("Enter student ID to publish results: ").strip()
                result = server_connection.publish_results(student_id)
                print(f"Result: {result}")
                
                if "published" in result.lower():
                    score = server_connection.retrieve_score(student_id)
                    print(f"Score for {student_id}: {score}/10")
                    
            elif choice == "3":
                status = server_connection.get_complete_status()
                print("\nComplete Student Status:")
                for student, stat in status.items():
                    print(f"  {student}: {stat}")
                    
            elif choice == "4":
                break
            else:
                print("Invalid choice!")

def start_teacher_clock():
    teacher = BerkeleyTeacher()
    
    # Set initial time
    try:
        h, m = map(int, input("Enter Teacher's time (HH MM): ").split())
        teacher.set_initial_time(h, m)
    except:
        print("Using default time 10:10")
        teacher.set_initial_time(10, 10)
    
    # Start XML-RPC server
    rpc_server = SimpleXMLRPCServer(("localhost", 8003), allow_none=True)
    rpc_server.register_function(teacher.get_time, "get_time")
    rpc_server.register_function(teacher.adjust_time, "adjust_time")
    rpc_server.register_function(teacher.set_initial_time, "set_initial_time")
    
    print("Teacher Clock Server running on port 8003")
    print("Waiting for synchronization...")
    rpc_server.serve_forever()

def start_cheating_teacher():
    teacher = CheatingDetectionTeacher()
    
    cheating_server = SimpleXMLRPCServer(("localhost", 9002), allow_none=True)
    cheating_server.register_function(teacher.record_incident, "record_incident")
    cheating_server.register_function(teacher.get_incidents, "get_incidents")
    
    print("Cheating Detection Teacher Server running on port 9002...")
    print("Monitoring for cheating incidents...")
    cheating_server.serve_forever()

def start_teacher_mutex():
    teacher = MutualExclusionTeacher("teacher", 8002, 1)
    teacher.start_server()

def main():
    print("="*60)
    print("DISTRIBUTED SYSTEMS TEACHER CLIENT")
    print("="*60)
    print("1. Berkeley Clock Synchronization (Teacher Clock)")
    print("2. Cheating Detection System (Teacher Server)")
    print("3. Mutual Exclusion System (Teacher)")
    print("4. Online Exam Control Panel")
    print("5. Load Balancing Monitor")
    print("6. Exit")
    
    choice = input("\nSelect option (1-6): ").strip()
    
    if choice == "1":
        start_teacher_clock()
    elif choice == "2":
        start_cheating_teacher()
    elif choice == "3":
        start_teacher_mutex()
    elif choice == "4":
        controller = ExamController()
        controller.manage_examination()
    elif choice == "5":
        monitor = LoadBalancingMonitor()
        monitor.monitor_system()
    elif choice == "6":
        print("Goodbye!")
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()