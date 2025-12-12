# controller.py (Integrated Controller) - UPDATED WITH DISTRIBUTED DATABASE
import xmlrpc.client
import time
import random
from xmlrpc.client import ServerProxy

# ===== EXPERIMENT 8: Distributed Database Controller =====
class DistributedDatabaseController:
    def __init__(self):
        self.database_nodes = {
            "Node-1": "http://localhost:9100",
            "Node-2": "http://localhost:9101",
            "Node-3": "http://localhost:9102"
        }
    
    def setup_replication(self):
        """Setup replication network between all nodes"""
        print("\n🔄 Setting up Distributed Database Replication...")
        
        success_count = 0
        for node_name, node_url in self.database_nodes.items():
            try:
                node = ServerProxy(node_url)
                # Add other nodes as replicas
                for replica_name, replica_url in self.database_nodes.items():
                    if replica_name != node_name:
                        node.add_replica_node(replica_url)
                print(f"✓ {node_name} replication configured")
                success_count += 1
            except Exception as e:
                print(f"✗ {node_name} configuration failed: {e}")
        
        print(f"\n✅ Replication setup: {success_count}/3 nodes configured")
        return success_count == 3
    
    def test_replication(self):
        """Test replication by updating data and checking consistency"""
        print("\n🧪 Testing Replication...")
        
        # Test data
        test_roll = "23102A0001"
        test_subject = "ESE"
        test_mark = random.randint(45, 60)
        
        print(f"Updating {test_roll}: {test_subject} = {test_mark}")
        
        # Update via Node-1
        try:
            node1 = ServerProxy(self.database_nodes["Node-1"])
            result = node1.update_student(test_roll, test_subject, test_mark, "controller_test")
            print(f"✓ Update result: {result}")
        except Exception as e:
            print(f"✗ Update failed: {e}")
            return False
        
        # Check consistency across all nodes
        print("\n🔍 Checking consistency across nodes...")
        time.sleep(2)  # Allow time for replication
        
        consistent = True
        for node_name, node_url in self.database_nodes.items():
            try:
                node = ServerProxy(node_url)
                student = node.get_student(test_roll)
                if student and student[test_subject] == test_mark:
                    print(f"✓ {node_name}: Consistent (ESE={student[test_subject]})")
                else:
                    print(f"✗ {node_name}: Inconsistent")
                    consistent = False
            except Exception as e:
                print(f"✗ {node_name}: Error - {e}")
                consistent = False
        
        if consistent:
            print("\n🎉 Replication Test: SUCCESS - All nodes consistent!")
        else:
            print("\n❌ Replication Test: FAILED - Inconsistencies detected!")
        
        return consistent
    
    def show_database_status(self):
        """Show status of all database nodes"""
        print("\n" + "="*60)
        print("DISTRIBUTED DATABASE STATUS")
        print("="*60)
        
        for node_name, node_url in self.database_nodes.items():
            try:
                node = ServerProxy(node_url)
                status = node.get_database_status()
                print(f"\n📊 {node_name}:")
                print(f"   Database: {status['database_file']}")
                print(f"   Students: {status['total_students']}")
                print(f"   Replicas: {status['replica_nodes']}")
                print(f"   Replica URLs: {status['replicas']}")
            except Exception as e:
                print(f"\n❌ {node_name}: Unreachable - {e}")

# ===== EXPERIMENT 1: Berkeley Clock Synchronization =====
class ClockController:
    def __init__(self):
        self.server_url = "http://localhost:8000"
    
    def trigger_synchronization(self):
        """Trigger Berkeley clock synchronization"""
        print("\n🕐 Triggering Berkeley Clock Synchronization...")
        
        try:
            server_proxy = ServerProxy(self.server_url)
            result = server_proxy.synchronize_clocks()
            print(f"Synchronization: {result}")
            return result
        except Exception as e:
            print(f"Synchronization failed: {e}")
            return "Failed"

# ===== EXPERIMENT 2: Cheating Detection System =====
class CheatingController:
    def __init__(self):
        self.cheating_server_url = "http://localhost:9001"
        self.teacher_server_url = "http://localhost:9002"
    
    def get_cheating_stats(self):
        """Get cheating statistics"""
        try:
            cheating_proxy = ServerProxy(self.cheating_server_url)
            stats = cheating_proxy.get_cheating_stats()
            
            print("\n🚨 CHEATING STATISTICS:")
            print("-" * 25)
            if stats:
                for student_id, count in stats.items():
                    print(f"Student {student_id}: {count} incident(s)")
            else:
                print("No cheating incidents recorded")
            
            return stats
        except Exception as e:
            print(f"Failed to get cheating stats: {e}")
            return {}
    
    def get_incident_log(self):
        """Get complete incident log from teacher server"""
        try:
            teacher_proxy = ServerProxy(self.teacher_server_url)
            incidents = teacher_proxy.get_incident_log()
            
            print("\n📋 COMPLETE INCIDENT LOG:")
            print("-" * 30)
            if incidents:
                for incident in incidents:
                    print(f"Student: {incident['student_name']} ({incident['student_id']})")
                    print(f"Action: {incident['action']}")
                    print(f"Time: {incident['timestamp']}")
                    print("-" * 20)
            else:
                print("No incidents recorded")
            
            return incidents
        except Exception as e:
            print(f"Failed to get incident log: {e}")
            return []

# ===== EXPERIMENT 6: Online Exam System =====
class ExamController:
    def __init__(self):
        self.exam_server_url = "http://localhost:9000"
    
    def get_exam_status(self):
        """Get complete exam status"""
        try:
            exam_proxy = ServerProxy(self.exam_server_url)
            status = exam_proxy.get_complete_status()
            
            print("\n📊 COMPLETE EXAM STATUS:")
            print("-" * 30)
            if status:
                for student, student_status in status.items():
                    print(f"{student}: {student_status}")
            else:
                print("No students in exam system")
            
            return status
        except Exception as e:
            print(f"Failed to get exam status: {e}")
            return {}
    
    def publish_all_results(self):
        """Publish results for all students"""
        try:
            exam_proxy = ServerProxy(self.exam_server_url)
            status = self.get_exam_status()
            
            published_count = 0
            for student in status.keys():
                result = exam_proxy.publish_results(student)
                if "published" in result.lower():
                    published_count += 1
                    print(f"✓ Results published for {student}")
            
            print(f"\n📨 Published results for {published_count} students")
            return published_count
        except Exception as e:
            print(f"Failed to publish results: {e}")
            return 0

# ===== EXPERIMENT 7: Load Balancing System =====
class LoadBalancingController:
    def __init__(self):
        self.load_balancer_url = "http://localhost:9005"
        self.backend_servers = [
            "http://localhost:9010",
            "http://localhost:9011", 
            "http://localhost:9012"
        ]
    
    def monitor_system(self):
        """Monitor load balancing system"""
        print("\n" + "="*50)
        print("LOAD BALANCING SYSTEM MONITOR")
        print("="*50)
        
        # Check load balancer
        try:
            lb_proxy = ServerProxy(self.load_balancer_url)
            lb_stats = lb_proxy.get_server_stats()
            
            print("\n📈 LOAD BALANCER STATISTICS:")
            print("-" * 30)
            total_requests = 0
            for server, data in lb_stats.items():
                status = "ACTIVE" if data["active"] else "INACTIVE"
                requests = data["requests"]
                total_requests += requests
                print(f"{server}: {status} | Requests: {requests}")
            
            print(f"\nTotal requests processed: {total_requests}")
        except Exception as e:
            print(f"Load balancer unreachable: {e}")
        
        # Check backend servers
        print("\n🖥️ BACKEND SERVER STATUS:")
        print("-" * 25)
        for server_url in self.backend_servers:
            try:
                proxy = ServerProxy(server_url)
                health = proxy.health_check()
                stats = proxy.get_stats()
                print(f"✓ {server_url}")
                print(f"  Health: {health}")
                print(f"  Requests: {stats['total_requests']}")
                print(f"  Avg Time: {stats['average_time']:.2f}s")
            except Exception as e:
                print(f"✗ {server_url}: Unreachable")
    
    def simulate_traffic(self, num_requests=10):
        """Simulate traffic to test load balancing"""
        print(f"\n🚀 Simulating {num_requests} requests...")
        
        try:
            lb_proxy = ServerProxy(self.load_balancer_url)
            
            for i in range(num_requests):
                student_data = f"Student-{i+1} - Request-{random.randint(1000, 9999)}"
                result = lb_proxy.process_request(student_data, "round_robin")
                print(f"Request {i+1}: {result}")
                time.sleep(0.5)  # Small delay between requests
            
            print(f"\n✅ Simulated {num_requests} requests successfully")
        except Exception as e:
            print(f"Traffic simulation failed: {e}")

def main():
    print("="*70)
    print("DISTRIBUTED SYSTEMS INTEGRATED CONTROLLER")
    print("="*70)
    
    # Initialize controllers
    clock_ctrl = ClockController()
    cheating_ctrl = CheatingController()
    exam_ctrl = ExamController()
    lb_ctrl = LoadBalancingController()
    db_ctrl = DistributedDatabaseController()
    
    while True:
        print("\n" + "="*50)
        print("CONTROLLER MENU")
        print("="*50)
        print("1.  Berkeley Clock Synchronization")
        print("2.  Cheating Detection System")
        print("3.  Online Exam System")
        print("4.  Load Balancing System")
        print("5.  Distributed Database with Replication")
        print("6.  Run All Systems Check")
        print("7.  Exit")
        
        choice = input("\nSelect option (1-7): ").strip()
        
        if choice == "1":
            print("\n[EXPERIMENT 1] Berkeley Clock Synchronization")
            clock_ctrl.trigger_synchronization()
        
        elif choice == "2":
            print("\n[EXPERIMENT 2] Cheating Detection System")
            print("1. Get Cheating Statistics")
            print("2. Get Incident Log")
            
            sub_choice = input("Select option (1-2): ").strip()
            if sub_choice == "1":
                cheating_ctrl.get_cheating_stats()
            elif sub_choice == "2":
                cheating_ctrl.get_incident_log()
            else:
                print("Invalid choice!")
        
        elif choice == "3":
            print("\n[EXPERIMENT 6] Online Exam System")
            print("1. Get Exam Status")
            print("2. Publish All Results")
            
            sub_choice = input("Select option (1-2): ").strip()
            if sub_choice == "1":
                exam_ctrl.get_exam_status()
            elif sub_choice == "2":
                exam_ctrl.publish_all_results()
            else:
                print("Invalid choice!")
        
        elif choice == "4":
            print("\n[EXPERIMENT 7] Load Balancing System")
            print("1. Monitor System")
            print("2. Simulate Traffic")
            
            sub_choice = input("Select option (1-2): ").strip()
            if sub_choice == "1":
                lb_ctrl.monitor_system()
            elif sub_choice == "2":
                try:
                    num = int(input("Number of requests to simulate (default 10): ") or "10")
                    lb_ctrl.simulate_traffic(num)
                except ValueError:
                    print("Invalid number!")
            else:
                print("Invalid choice!")
        
        elif choice == "5":
            print("\n[EXPERIMENT 8] Distributed Database with Replication")
            print("1. Setup Replication Network")
            print("2. Test Replication")
            print("3. Show Database Status")
            
            sub_choice = input("Select option (1-3): ").strip()
            if sub_choice == "1":
                db_ctrl.setup_replication()
            elif sub_choice == "2":
                db_ctrl.test_replication()
            elif sub_choice == "3":
                db_ctrl.show_database_status()
            else:
                print("Invalid choice!")
        
        elif choice == "6":
            print("\n" + "="*60)
            print("RUNNING COMPLETE SYSTEMS CHECK")
            print("="*60)
            
            # Check Distributed Database
            print("\n1. Checking Distributed Database...")
            db_ctrl.setup_replication()
            db_ctrl.test_replication()
            
            # Check Load Balancing
            print("\n2. Checking Load Balancing System...")
            lb_ctrl.monitor_system()
            lb_ctrl.simulate_traffic(5)
            
            # Check Exam System
            print("\n3. Checking Exam System...")
            exam_ctrl.get_exam_status()
            
            # Check Cheating Detection
            print("\n4. Checking Cheating Detection...")
            cheating_ctrl.get_cheating_stats()
            
            # Synchronize Clocks
            print("\n5. Synchronizing Clocks...")
            clock_ctrl.trigger_synchronization()
            
            print("\n✅ Complete Systems Check Finished!")
        
        elif choice == "7":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice!")

if __name__ == "__main__":
    main()