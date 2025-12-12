# Distributed Systems Integrated Project — Exam Proctoring System

An integrated distributed systems platform implementing multiple distributed computing experiments using XML-RPC communication. This repository contains a unified exam proctoring system that demonstrates several classic distributed systems concepts and ties them together into an end-to-end, runnable project.

## What We Built

This project combines 6 distributed systems experiments into a unified platform and an end-to-end "Exam Proctoring System":

1. Berkeley Clock Synchronization  
   - Synchronizes clocks across server, student, and teacher nodes using the Berkeley averaging approach (master polls slaves, computes offsets, and instructs adjustments).

2. Cheating Detection System  
   - Real-time proctoring that monitors student client events (focus switches, repeated answers, suspicious patterns). Supports configurable warning and termination policies and logs incidents for teacher review.

3. Mutual Exclusion (Ricart-Agrawala)  
   - Distributed mutual exclusion for coordinating access to shared resources (e.g., writing results, updating question bank).

4. Online Exam System  
   - Teacher and student interfaces for creating/publishing exams, taking timed exams, and automatic result collection and distribution.

5. Load Balancing  
   - Frontend balancer distributes requests across backend exam servers using weighted round-robin and least-connections strategies to maintain responsiveness under load.

6. Distributed Database  
   - Multi-node SQLite setup with simple replication and consistency checks across three database nodes; provides fault-tolerant storage for exams, answers, and logs.

## Architecture Overview

- Communication: XML-RPC is used for RPC-style communication between nodes (server↔clients, inter-server).
- Node Types:
  - controller: Admin/coordination panel for experiments.
  - server: Multi-mode server script (clock node, exam backend, or DB node).
  - student: Student-facing client which collects local telemetry and takes exams.
  - teacher: Teacher-facing client to create exams, view logs, and publish results.
  - balancer: Optional front-facing component that routes requests to backends.
- Persistence: Each DB node uses SQLite files. Replication is implemented as periodic syncs and checksum-based reconciliation.
- Synchronization: Berkeley algorithm for clock sync; Ricart-Agrawala for mutual exclusion.
- Deployment: Designed to run locally for demos (multiple terminals) or on different hosts for distributed experimentation.

## Files and Components

- `controller.py` - Central controller that coordinates experiments, starts/stops services and provides an admin control panel.
- `server.py` - Multi-purpose server script. When launched it can act as a clock-sync node, exam backend, database node, etc., depending on parameters.
- `student.py` - Student CLI client for taking exams and sending telemetry/events to exam servers for cheating detection.
- `teacher.py` - Teacher CLI client for creating/publishing exams, viewing logs, and managing results.
- `utils/` - Helper modules (parsers, config loaders, logging helpers). (If missing, create it for shared helpers.)
- `config.example.json` - Example configuration showing port mappings and node roles (create/copy this to `config.json`).
- `requirements.txt` - Python dependency listing (create if missing).

Note: Exact filenames and structure can vary. Consult the scripts for accepted CLI flags and environment variables.

## Quick Start

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   # or at minimum:
   pip install openpyxl
   ```

2. Configure nodes (optional):
   - Copy `config.example.json` to `config.json` and edit ports, hostnames and node roles. The code uses default ports if no config present.

3. Start server nodes (run in separate terminals or background processes):
   ```bash
   python server.py
   # server.py prompts for mode (berkeley, exam, db, etc.)
   # or:
   python server.py --mode exam --id backend1 --port 9000
   ```

4. Run clients and controller:
   ```bash
   python student.py    # Student interface
   python teacher.py    # Teacher interface
   python controller.py # Central control panel (admin)
   ```

## Default Ports (suggested)

- 8000-8003: Clock synchronization nodes (master + slaves)
- 9000-9002: Exam servers and cheating detection endpoints
- 9005, 9010-9012: Load balancing and backend servers
- 9100-9102: Distributed database nodes

Adjust ports via `config.json` or CLI flags.

## Cheating Detection — Details

- Client-side telemetry:
  - Focus change / window blur (student switching tabs or windows)
  - Rapid or repeated answer changes
  - Unusual timing patterns compared to average completion times
  - Multiple concurrent connections from same client (suspicious)
- Policy:
  - Warning threshold: configurable number of suspicious events that triggers an on-screen warning and logs the event.
  - Termination threshold: configurable count that flags or optionally ends an exam session.
- Workflow:
  - Student client sends events to the exam server.
  - Server evaluates events against configured thresholds and issues warnings, logs incidents to DB, and notifies teacher as needed.
- Logging & Evidence:
  - All incidents are stored in the distributed DB with timestamps and contextual data for teacher review.

## Mutual Exclusion & Concurrency

- Ricart-Agrawala algorithm implemented to protect critical sections where multiple nodes might update the same resource (e.g., result files, question bank).
- Mutual exclusion is optional/togglable at points of contention; consult `server.py` to enable/disable or adapt semantics.

## Distributed Database & Replication

- Three SQLite nodes replicate data using:
  - Periodic sync (pull/push missing transactions)
  - Checksum-based consistency checks for key tables
- Reconciliation:
  - On startup, DB nodes reconcile differences by requesting missing rows/transactions from peers.
  - The system aims for eventual consistency; strong consistency is not guaranteed in the current simple implementation.
- Backup:
  - Periodically copy the SQLite file or export to SQL for backups.

## Load Balancing

- Balancer routes requests to backend servers using:
  - Weighted round-robin (weight-based distribution)
  - Least-connections (route to the backend with lowest active connections)
- Backends must implement a healthcheck endpoint which balancer polls to avoid routing to unhealthy nodes.

## Running a Demo / Test Scenario

Suggested manual scenario to demonstrate core features:
1. Start three DB nodes: `python server.py --mode db --id db1 --port 9100`, etc.
2. Start a clock master and two slaves (8000..).
3. Start two exam backend servers (9000, 9001) and the balancer (9005).
4. Launch one teacher client and two student clients.
5. Create and start an exam; simulate focus switches from a student to trigger warnings/termination; observe logs and DB replication.

Consider adding automated unit/integration tests around:
- Cheating detection thresholds
- Berkeley clock convergence
- Mutual exclusion correctness
- DB replication reconciliation

## Troubleshooting

- Node fails to start:
  - Ensure the configured port is free.
  - Check logs in `./logs/` or console output.
- Replication problems:
  - Ensure DB nodes can reach each other and that clock drift is not extreme.
  - Re-run reconciliation or copy latest DB snapshot to peers in emergencies.
- XML-RPC errors:
  - Verify hostnames/ports and network/firewall settings.
  - Use the `--host` `--port` flags or config to match actual network interfaces.

## Tips & Best Practices

- Use virtualenv to isolate dependencies.
- Run each node in a separate terminal or use `tmux`/`screen` to manage multiple processes locally.
- For multi-machine setups, ensure ports are reachable and firewall rules allow traffic between nodes.

## Contributing

Contributions welcome. Suggested improvements:
- Add automated test suites for cheating detection and replication logic.
- Provide Dockerfiles and docker-compose to bring up a multi-node demo locally.
- Add a web-based UI for teacher and controller dashboards.
- Improve replication protocol for stronger consistency and conflict resolution.

When opening a PR, include tests and update the README with any new setup steps.

## License

This project is provided under the MIT License. Update if you use a different license.

## Contact / Author

Maintained by Sahil946141. Open an issue or PR if you need help or want to propose changes.
