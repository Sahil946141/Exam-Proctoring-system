# server.py (Integrated with Online Exam System) - UPDATED WITH DISTRIBUTED DATABASE
from xmlrpc.server import SimpleXMLRPCServer
from xmlrpc.client import ServerProxy
import time
import datetime
import threading
from threading import RLock
import random
import sqlite3
import json

# ===== EXPERIMENT 8: Distributed Database Server =====
class DistributedDatabaseServer:
    def __init__(self, node_name, port):
        self.node_name = node_name
        self.port = port
        self.database_file = f"student_db_{node_name}.db"
        self.replica_nodes = []  # List of other database nodes
        self.lock = RLock()
        self.setup_database()
    
    def setup_database(self):
        """Initialize SQLite database with student table"""
        with sqlite3.connect(self.database_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    roll_number TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    ISA INTEGER DEFAULT 0,
                    MSE INTEGER DEFAULT 0,
                    ESE INTEGER DEFAULT 0,
                    total INTEGER DEFAULT 0,
                    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_by TEXT DEFAULT 'System'
                )
            ''')
            
            # Insert sample data if empty
            cursor.execute("SELECT COUNT(*) FROM students")
            if cursor.fetchone()[0] == 0:
                sample_students = [
                    ("23102A0001", "John", 16, 29, 48, 93),
                    ("23102A0002", "Emma", 17, 32, 52, 101),
                    ("23102A0003", "Mike", 14, 26, 42, 82),
                    ("23102A0004", "Sarah", 19, 31, 55, 105)
                ]
                cursor.executemany('''
                    INSERT INTO students (roll_number, name, ISA, MSE, ESE, total)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', sample_students)
            conn.commit()
    
    def add_replica_node(self, replica_url):
        """Add a replica node to the replication network"""
        if replica_url not in self.replica_nodes:
            self.replica_nodes.append(replica_url)
            print(f"[{self.node_name}] Added replica: {replica_url}")
        return True
    
    def get_student(self, roll_number):
        """Retrieve student data by roll number"""
        with sqlite3.connect(self.database_file) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT roll_number, name, ISA, MSE, ESE, total, 
                       last_updated, updated_by 
                FROM students WHERE roll_number = ?
            ''', (roll_number,))
            row = cursor.fetchone()
            
            if row:
                return {
                    "roll_number": row[0],
                    "name": row[1],
                    "ISA": row[2],
                    "MSE": row[3],
                    "ESE": row[4],
                    "total": row[5],
                    "last_updated": row[6],
                    "updated_by": row[7]
                }
            return None
    
    def update_student(self, roll_number, subject, new_mark, updated_by="Unknown"):
        """Update student marks and propagate to replicas"""
        with self.lock:
            # Validate subject
            if subject not in ["ISA", "MSE", "ESE"]:
                return f"Invalid subject: {subject}"
            
            with sqlite3.connect(self.database_file) as conn:
                cursor = conn.cursor()
                
                # Get current student data
                cursor.execute('''
                    SELECT ISA, MSE, ESE FROM students WHERE roll_number = ?
                ''', (roll_number,))
                result = cursor.fetchone()
                
                if not result:
                    return f"Student {roll_number} not found"
                
                # Update the specific subject
                isa, mse, ese = result
                if subject == "ISA":
                    isa = new_mark
                elif subject == "MSE":
                    mse = new_mark
                elif subject == "ESE":
                    ese = new_mark
                
                total = isa + mse + ese
                
                # Update database
                cursor.execute('''
                    UPDATE students 
                    SET ISA = ?, MSE = ?, ESE = ?, total = ?, 
                        last_updated = CURRENT_TIMESTAMP, updated_by = ?
                    WHERE roll_number = ?
                ''', (isa, mse, ese, total, updated_by, roll_number))
                conn.commit()
                
                print(f"[{self.node_name}] Updated {roll_number}: {subject}={new_mark}, total={total}")
            
            # Propagate update to all replica nodes
            self.propagate_update(roll_number, subject, new_mark, updated_by)
            
            return f"Updated {roll_number}: {subject}={new_mark}"
    
    def propagate_update(self, roll_number, subject, new_mark, updated_by):
        """Propagate update to all replica nodes"""
        for replica_url in self.replica_nodes:
            try:
                replica = ServerProxy(replica_url)
                replica.receive_update(roll_number, subject, new_mark, updated_by)
                print(f"[{self.node_name}] Update propagated to {replica_url}")
            except Exception as e:
                print(f"[{self.node_name}] Failed to propagate to {replica_url}: {e}")
    
    def receive_update(self, roll_number, subject, new_mark, updated_by):
        """Receive update from another node in the replication network"""
        with self.lock:
            print(f"[{self.node_name}] Received update: {roll_number} {subject}={new_mark}")
            
            with sqlite3.connect(self.database_file) as conn:
                cursor = conn.cursor()
                
                # Get current values
                cursor.execute('''
                    SELECT ISA, MSE, ESE FROM students WHERE roll_number = ?
                ''', (roll_number,))
                result = cursor.fetchone()
                
                if not result:
                    return f"Student {roll_number} not found"
                
                # Update specific subject
                isa, mse, ese = result
                if subject == "ISA":
                    isa = new_mark
                elif subject == "MSE":
                    mse = new_mark
                elif subject == "ESE":
                    ese = new_mark
                
                total = isa + mse + ese
                
                # Apply update
                cursor.execute('''
                    UPDATE students 
                    SET ISA = ?, MSE = ?, ESE = ?, total = ?, 
                        last_updated = CURRENT_TIMESTAMP, updated_by = ?
                    WHERE roll_number = ?
                ''', (isa, mse, ese, total, f"Replica: {updated_by}", roll_number))
                conn.commit()
            
            return f"Replica updated: {roll_number}"
    
    def get_database_status(self):
        """Return database status information"""
        with sqlite3.connect(self.database_file) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM students")
            total_students = cursor.fetchone()[0]
            
            return {
                "node_name": self.node_name,
                "database_file": self.database_file,
                "total_students": total_students,
                "replica_nodes": len(self.replica_nodes),
                "replicas": self.replica_nodes
            }

# ===== EXPERIMENT 7: Load Balancing System =====
class LoadBalancer:
    def __init__(self):
        self.backend_servers = [
            "http://localhost:9010",
            "http://localhost:9011", 
            "http://localhost:9012"
        ]
        self.server_weights = [3, 2, 1]  # Weighted distribution
        self.server_stats = {server: {"requests": 0, "active": True} for server in self.backend_servers}
        self.lock = RLock()
    
    def health_check(self):
        """Check health of all backend servers"""
        print("\n[Load Balancer] Performing health check...")
        for server in self.backend_servers:
            try:
                proxy = ServerProxy(server)
                status = proxy.health_check()
                self.server_stats[server]["active"] = True
                print(f"  ✓ {server} - Healthy")
            except:
                self.server_stats[server]["active"] = False
                print(f"  ✗ {server} - Unhealthy")
    
    def get_server_stats(self):
        """Return current server statistics"""
        return self.server_stats
    
    def weighted_round_robin(self):
        """Weighted round robin load balancing algorithm"""
        active_servers = [s for s in self.backend_servers if self.server_stats[s]["active"]]
        if not active_servers:
            return None
        
        # Create weighted list based on server weights
        weighted_list = []
        for i, server in enumerate(active_servers):
            weight = self.server_weights[i] if i < len(self.server_weights) else 1
            weighted_list.extend([server] * weight)
        
        # Select server using round robin
        with self.lock:
            if not hasattr(self, 'current_index'):
                self.current_index = 0
            
            selected_server = weighted_list[self.current_index % len(weighted_list)]
            self.current_index += 1
            self.server_stats[selected_server]["requests"] += 1
            
            print(f"[Load Balancer] Selected server: {selected_server}")
            print(f"[Load Balancer] Request count: {self.server_stats[selected_server]['requests']}")
            
            return selected_server
    
    def least_connections(self):
        """Least connections load balancing algorithm"""
        active_servers = [s for s in self.backend_servers if self.server_stats[s]["active"]]
        if not active_servers:
            return None
        
        # Find server with least requests
        selected_server = min(active_servers, key=lambda s: self.server_stats[s]["requests"])
        
        with self.lock:
            self.server_stats[selected_server]["requests"] += 1
            print(f"[Load Balancer] Selected server (Least Connections): {selected_server}")
            print(f"[Load Balancer] Request count: {self.server_stats[selected_server]['requests']}")
            
            return selected_server
    
    def process_request(self, student_data, algorithm="round_robin"):
        """Process request using selected load balancing algorithm"""
        print(f"\n[Load Balancer] Received request for: {student_data}")
        
        # Perform health check
        self.health_check()
        
        # Select server based on algorithm
        if algorithm == "round_robin":
            selected_server = self.weighted_round_robin()
        elif algorithm == "least_connections":
            selected_server = self.least_connections()
        else:
            selected_server = self.weighted_round_robin()
        
        if not selected_server:
            return "Error: No backend servers available"
        
        try:
            # Forward request to selected backend server
            proxy = ServerProxy(selected_server)
            result = proxy.process_student_request(student_data)
            return f"Processed by {selected_server}: {result}"
        except Exception as e:
            # Mark server as unhealthy and retry
            self.server_stats[selected_server]["active"] = False
            print(f"[Load Balancer] Server {selected_server} failed, retrying...")
            return self.process_request(student_data, algorithm)

# ===== Backend Server for Load Balancing =====
class BackendServer:
    def __init__(self, server_id):
        self.server_id = server_id
        self.processed_requests = []
    
    def health_check(self):
        """Health check endpoint"""
        return f"Backend Server {self.server_id} - Healthy"
    
    def process_student_request(self, student_data):
        """Process student request (simulate work)"""
        processing_time = random.uniform(0.5, 2.0)
        time.sleep(processing_time)
        
        # Simulate processing - form submission, data validation, etc.
        result = f"Student {student_data} processed in {processing_time:.2f}s"
        self.processed_requests.append({
            "student": student_data,
            "processing_time": processing_time,
            "timestamp": datetime.datetime.now().strftime('%H:%M:%S')
        })
        
        print(f"[Backend {self.server_id}] {result}")
        return result
    
    def get_stats(self):
        """Get server statistics"""
        return {
            "server_id": self.server_id,
            "total_requests": len(self.processed_requests),
            "average_time": sum(r["processing_time"] for r in self.processed_requests) / len(self.processed_requests) if self.processed_requests else 0,
            "requests": self.processed_requests
        }

# ===== EXPERIMENT 1: Berkeley Clock Synchronization =====
class BerkeleyServer:
    def __init__(self):
        self.server_time = 0
        self.student_url = "http://localhost:8002"
        self.teacher_url = "http://localhost:8003"
    
    def minutes_to_time_str(self, minutes):
        """Convert minutes to HH:MM format"""
        hours = int(minutes // 60)
        mins = int(minutes % 60)
        return f"{hours:02d}:{mins:02d}"
    
    def set_initial_time(self, hours, minutes):
        """Set server's initial time"""
        self.server_time = hours * 60 + minutes
        print(f"Server time set to: {self.minutes_to_time_str(self.server_time)}")
        return True
    
    def get_server_time(self):
        """Return server's current time"""
        return self.server_time
    
    def synchronize_clocks(self):
        """Main Berkeley synchronization algorithm"""
        print("\n" + "="*50)
        print("STARTING BERKELEY CLOCK SYNCHRONIZATION")
        print("="*50)
        
        # Step 1: Get times from all nodes
        print("\n[Step 1] Collecting times from all nodes:")
        
        nodes_data = []
        
        try:
            student_proxy = ServerProxy(self.student_url)
            student_time = student_proxy.get_time()
            nodes_data.append(("Student", student_time))
            print(f"Student time: {self.minutes_to_time_str(student_time)}")
        except Exception as e:
            print(f"Failed to get student time: {e}")
            return "Synchronization failed"
        
        try:
            teacher_proxy = ServerProxy(self.teacher_url)
            teacher_time = teacher_proxy.get_time()
            nodes_data.append(("Teacher", teacher_time))
            print(f"Teacher time: {self.minutes_to_time_str(teacher_time)}")
        except Exception as e:
            print(f"Failed to get teacher time: {e}")
            return "Synchronization failed"
        
        server_time = self.server_time
        nodes_data.append(("Server", server_time))
        print(f"Server time: {self.minutes_to_time_str(server_time)}")
        
        # Step 2: Calculate average time (Berkeley Algorithm)
        print("\n[Step 2] Calculating average time:")
        times = [student_time, teacher_time, server_time]
        average_time = sum(times) / len(times)
        print(f"Average time: {self.minutes_to_time_str(average_time)}")
        
        # Step 3: Calculate adjustments
        print("\n[Step 3] Calculating adjustments:")
        
        adjustments = {}
        for node_name, node_time in nodes_data:
            adjustment = int(average_time - node_time)
            adjustments[node_name] = adjustment
            print(f"{node_name} adjustment: {adjustment:+d} minutes")
        
        # Step 4: Apply adjustments
        print("\n[Step 4] Applying adjustments:")
        
        # Adjust server time
        old_time = self.server_time
        self.server_time = int(average_time)
        print(f"Server: {self.minutes_to_time_str(old_time)} → {self.minutes_to_time_str(self.server_time)}")
        
        # Adjust student time
        try:
            result = student_proxy.adjust_time(adjustments['Student'])
            print(f"Student: {result}")
        except Exception as e:
            print(f"Failed to adjust student time: {e}")
        
        # Adjust teacher time
        try:
            result = teacher_proxy.adjust_time(adjustments['Teacher'])
            print(f"Teacher: {result}")
        except Exception as e:
            print(f"Failed to adjust teacher time: {e}")
        
        print("\n[Step 5] Synchronization completed!")
        print(f"All clocks synchronized to: {self.minutes_to_time_str(average_time)}")
        
        return "Synchronization successful"

# ===== EXPERIMENT 2: Cheating Detection System =====
class CheatingDetectionServer:
    def __init__(self):
        self.teacher_server_url = "http://localhost:9002"
        try:
            self.teacher_proxy = ServerProxy(self.teacher_server_url, allow_none=True)
        except:
            self.teacher_proxy = None
        self.cheating_incidents = {}
    
    def report_cheating(self, student_id, student_name):
        # Count how many times this student has cheated
        incident_count = self.cheating_incidents.get(student_id, 0) + 1
        self.cheating_incidents[student_id] = incident_count
        
        if incident_count == 1:
            # First offense - issue warning
            print(f"First cheating incident: {student_name} ({student_id})")
            if self.teacher_proxy:
                self.teacher_proxy.record_incident(student_id, student_name, "warning")
            return "warning"
        
        elif incident_count == 2:
            # Second offense - terminate exam
            print(f"Second cheating incident: {student_name} ({student_id}) - TERMINATING")
            if self.teacher_proxy:
                self.teacher_proxy.record_incident(student_id, student_name, "terminate")
            return "terminated"
        
        else:
            # Already terminated
            print(f"Additional cheating attempt: {student_name} (already terminated)")
            return "already_terminated"

    def get_cheating_stats(self):
        return self.cheating_incidents

# ===== EXPERIMENT 6: Online Exam System =====
class OnlineExamServer:
    def __init__(self):
        # Examination Questions Database
        self.EXAM_PAPER = [
            {
                "question_text": "What is NOT a primary objective of distributed systems?",
                "choices": ["A) Resource Sharing", "B) Scalability", "C) Centralized Control", "D) Fault Tolerance"],
                "correct_answer": "C"
            },
            {
                "question_text": "Which model uses processor pools assigned dynamically?",
                "choices": ["A) Minicomputer Model", "B) Workstation Model", "C) Processor Pool Model", "D) Hybrid Model"],
                "correct_answer": "C"
            },
            {
                "question_text": "Middleware primarily enables what in distributed systems?",
                "choices": ["A) Hardware control", "B) Communication coordination", "C) OS scheduling", "D) Data encryption"],
                "correct_answer": "B"
            },
            {
                "question_text": "Which represents middleware API self-learning?",
                "choices": ["A) REST", "B) HTTP", "C) FTP", "D) SMTP"],
                "correct_answer": "A"
            },
            {
                "question_text": "Common RPC protocol in distributed systems?",
                "choices": ["A) TCP", "B) HTTP", "C) gRPC", "D) SMTP"],
                "correct_answer": "C"
            },
            {
                "question_text": "Potential RPC failure causes include?",
                "choices": ["A) Network issues", "B) Lost messages", "C) Server crashes", "D) All mentioned"],
                "correct_answer": "D"
            },
            {
                "question_text": "Example of message-oriented middleware?",
                "choices": ["A) Kafka", "B) CORBA", "C) RMI", "D) JDBC"],
                "correct_answer": "A"
            },
            {
                "question_text": "Primary message broker function?",
                "choices": ["A) Message encryption", "B) Message routing", "C) Task scheduling", "D) Hardware management"],
                "correct_answer": "B"
            },
            {
                "question_text": "Algorithm for logical clock synchronization?",
                "choices": ["A) Bully Algorithm", "B) Ricart-Agrawala", "C) Lamport's Algorithm", "D) Token Ring"],
                "correct_answer": "C"
            },
            {
                "question_text": "Token-based mutual exclusion algorithm?",
                "choices": ["A) Centralized Algorithm", "B) Lamport's Algorithm", "C) Ricart-Agrawala", "D) Token-Based Algorithm"],
                "correct_answer": "D"
            }
        ]
        
        # Data storage
        self.student_status = {}
        self.exam_results = {}
        self.data_protection = RLock()

    def initialize_exam(self, student_identifier):
        with self.data_protection:
            self.student_status[student_identifier] = "Active"
            print(f"[EXAM SERVER] Exam initialized for {student_identifier}")
        return self.EXAM_PAPER

    def process_submission(self, student_identifier, student_responses, submission_method):
        with self.data_protection:
            if student_identifier in self.exam_results:
                self.student_status[student_identifier] = "Duplicate rejected"
                print(f"[EXAM ALERT] Duplicate from {student_identifier} via {submission_method}")
                return "Already submitted"
            
            # Calculate score
            correct_count = 0
            for index, question in enumerate(self.EXAM_PAPER):
                if index < len(student_responses) and student_responses[index].upper() == question["correct_answer"]:
                    correct_count += 1
            
            # Store results
            self.exam_results[student_identifier] = {
                "response_set": student_responses,
                "score_value": correct_count,
                "submission_time": datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                "submission_type": submission_method,
                "results_visible": False
            }
            self.student_status[student_identifier] = "Submitted"
            print(f"[EXAM SERVER] {student_identifier} submitted via {submission_method}, Score: {correct_count}/10")
            return "Submission successful"

    def check_student_status(self, student_identifier):
        return self.student_status.get(student_identifier, "Unknown")

    def retrieve_score(self, student_identifier):
        record = self.exam_results.get(student_identifier)
        if record and record.get("results_visible"):
            return record["score_value"]
        return "Pending release"

    def publish_results(self, student_identifier):
        if student_identifier in self.exam_results:
            self.exam_results[student_identifier]["results_visible"] = True
            self.student_status[student_identifier] = "Results available"
            print(f"[EXAM SERVER] Results published for {student_identifier}")
            return "Results published"
        return "No submission found"

    def get_complete_status(self):
        return self.student_status

def start_database_server(node_name, port):
    """Start Distributed Database Server"""
    database_server = DistributedDatabaseServer(node_name, port)
    
    server = SimpleXMLRPCServer(("localhost", port), allow_none=True)
    server.register_function(database_server.add_replica_node, "add_replica_node")
    server.register_function(database_server.get_student, "get_student")
    server.register_function(database_server.update_student, "update_student")
    server.register_function(database_server.receive_update, "receive_update")
    server.register_function(database_server.get_database_status, "get_database_status")
    
    print(f"Distributed Database {node_name} running on port {port}...")
    print(f"Database file: {database_server.database_file}")
    server.serve_forever()

def start_load_balancer():
    """Start Load Balancer Server"""
    load_balancer = LoadBalancer()
    
    server = SimpleXMLRPCServer(("localhost", 9005), allow_none=True)
    server.register_function(load_balancer.process_request, "process_request")
    server.register_function(load_balancer.get_server_stats, "get_server_stats")
    server.register_function(load_balancer.health_check, "health_check")
    
    print("Load Balancer running on port 9005...")
    print("Backend servers configured:")
    for server_url in load_balancer.backend_servers:
        print(f"  - {server_url}")
    
    server.serve_forever()

def start_backend_server(server_id, port):
    """Start Backend Server for Load Balancing"""
    backend_server = BackendServer(server_id)
    
    server = SimpleXMLRPCServer(("localhost", port), allow_none=True)
    server.register_function(backend_server.health_check, "health_check")
    server.register_function(backend_server.process_student_request, "process_student_request")
    server.register_function(backend_server.get_stats, "get_stats")
    
    print(f"Backend Server {server_id} running on port {port}...")
    server.serve_forever()

def start_berkeley_server():
    server = BerkeleyServer()
    
    # Set server's initial time
    try:
        h, m = map(int, input("Enter Server's time (HH MM): ").split())
        server.set_initial_time(h, m)
    except:
        print("Using default time 10:00")
        server.set_initial_time(10, 0)
    
    # Start XML-RPC server
    rpc_server = SimpleXMLRPCServer(("localhost", 8000), allow_none=True)
    rpc_server.register_function(server.get_server_time, "get_server_time")
    rpc_server.register_function(server.synchronize_clocks, "synchronize_clocks")
    rpc_server.register_function(server.set_initial_time, "set_initial_time")
    
    print("Berkeley Time Server running on port 8000")
    print("Use controller.py to trigger synchronization")
    print("Waiting for synchronization command...")
    
    rpc_server.serve_forever()

def start_cheating_server():
    server = CheatingDetectionServer()
    
    cheating_server = SimpleXMLRPCServer(("localhost", 9001), allow_none=True)
    
    # Register functions
    cheating_server.register_function(server.report_cheating, "report_cheating")
    cheating_server.register_function(server.get_cheating_stats, "get_cheating_stats")
    
    print("Cheating Detection Server running on port 9001...")
    cheating_server.serve_forever()

def start_exam_server():
    server = OnlineExamServer()
    
    exam_server = SimpleXMLRPCServer(("localhost", 9000), allow_none=True)
    
    # Register all exam functions
    exam_server.register_function(server.initialize_exam, "initialize_exam")
    exam_server.register_function(server.process_submission, "process_submission")
    exam_server.register_function(server.check_student_status, "check_student_status")
    exam_server.register_function(server.retrieve_score, "retrieve_score")
    exam_server.register_function(server.publish_results, "publish_results")
    exam_server.register_function(server.get_complete_status, "get_complete_status")
    
    print("Online Exam Server running on port 9000...")
    print("Ready for examination process...")
    exam_server.serve_forever()

def main():
    print("="*60)
    print("DISTRIBUTED SYSTEMS SERVER")
    print("="*60)
    print("1. Berkeley Clock Synchronization (Port 8000)")
    print("2. Cheating Detection System (Port 9001)")
    print("3. Online Exam System (Port 9000)")
    print("4. Load Balancer (Port 9005)")
    print("5. Backend Server 1 (Port 9010)")
    print("6. Backend Server 2 (Port 9011)")
    print("7. Backend Server 3 (Port 9012)")
    print("8. Distributed Database Node-1 (Port 9100)")
    print("9. Distributed Database Node-2 (Port 9101)")
    print("10. Distributed Database Node-3 (Port 9102)")
    print("11. Exit")
    
    choice = input("\nSelect server to start (1-11): ").strip()
    
    if choice == "1":
        start_berkeley_server()
    elif choice == "2":
        start_cheating_server()
    elif choice == "3":
        start_exam_server()
    elif choice == "4":
        start_load_balancer()
    elif choice == "5":
        start_backend_server("Backend-1", 9010)
    elif choice == "6":
        start_backend_server("Backend-2", 9011)
    elif choice == "7":
        start_backend_server("Backend-3", 9012)
    elif choice == "8":
        start_database_server("Node-1", 9100)
    elif choice == "9":
        start_database_server("Node-2", 9101)
    elif choice == "10":
        start_database_server("Node-3", 9102)
    elif choice == "11":
        print("Goodbye!")
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()