# Distributed Systems Integrated Project

An integrated distributed systems platform implementing multiple distributed computing experiments using XML-RPC communication.

## What We Built

This project combines **6 distributed systems experiments** into a unified platform:

1. **Berkeley Clock Synchronization** - Synchronizes clocks across server, student, and teacher nodes
2. **Cheating Detection System** - Monitors exam cheating with warning and termination policies
3. **Mutual Exclusion (Ricart-Agrawala)** - Distributed mutual exclusion for synchronized file access
4. **Online Exam System** - Complete exam platform with question management and result publishing
5. **Load Balancing** - Distributes requests across backend servers using weighted round-robin and least-connections
6. **Distributed Database** - Multi-node SQLite database with automatic replication and consistency

## Project Structure

- `controller.py` - Central controller to manage all experiments
- `server.py` - Server implementations for all experiments
- `student.py` - Student client interfaces
- `teacher.py` - Teacher client interfaces

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install openpyxl
   ```

2. **Start servers** (run in separate terminals):
   ```bash
   python server.py
   # Select which server to start (Berkeley, Exam, Database nodes, etc.)
   ```

3. **Run clients:**
   ```bash
   python student.py    # Student interface
   python teacher.py    # Teacher interface
   python controller.py # Central control panel
   ```

## How It Works

- **Communication**: All components communicate via XML-RPC
- **Database**: SQLite databases with replication across 3 nodes
- **Load Balancing**: Routes requests to backend servers based on load
- **Clock Sync**: Berkeley algorithm averages times and adjusts all nodes
- **Exam System**: Students take exams, system detects cheating, teacher publishes results

## Ports Used

- 8000-8003: Clock synchronization
- 9000-9002: Exam and cheating detection
- 9005, 9010-9012: Load balancing
- 9100-9102: Distributed database nodes

## Key Features

- Multi-node database replication with consistency checking
- Automatic load distribution across backend servers
- Real-time cheating detection and incident logging
- Synchronized clock management across distributed nodes
- Complete online examination workflow
