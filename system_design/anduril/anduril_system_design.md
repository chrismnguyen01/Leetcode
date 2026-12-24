# System Design Interview – Satellite Communication System

**Company:** Anduril Industries  
**Interview:** System Design  
**Example Prompt:** "Design a system that communicates with a satellite."  
**Purpose:** Prepare to design, explain, and defend a distributed software system that communicates with satellites through ground infrastructure.

---

# Table of Contents

1. [How to Approach the Interview](#1-how-to-approach-the-interview)
2. [Understanding the Problem](#2-understanding-the-problem)
3. [Requirements Gathering](#3-requirements-gathering)
4. [Functional Requirements](#4-functional-requirements)
5. [Non-Functional Requirements](#5-non-functional-requirements)
6. [System Architecture](#6-system-architecture)
7. [Communication Lifecycle](#7-communication-lifecycle)
8. [Ground Station Infrastructure](#8-ground-station-infrastructure)
9. [Satellite Architecture](#9-satellite-architecture)
10. [Communication Protocols](#10-communication-protocols)
11. [Command and Control](#11-command-and-control)
12. [Telemetry and Data Processing](#12-telemetry-and-data-processing)
13. [Distributed Systems Considerations](#13-distributed-systems-considerations)
14. [Reliability and Fault Tolerance](#14-reliability-and-fault-tolerance)
15. [Intermittent Connectivity](#15-intermittent-connectivity)
16. [Security](#16-security)
17. [Data Storage and Databases](#17-data-storage-and-databases)
18. [Scalability and Performance](#18-scalability-and-performance)
19. [Monitoring and Observability](#19-monitoring-and-observability)
20. [Failure Scenarios](#20-failure-scenarios)
21. [Tradeoffs and Design Decisions](#21-tradeoffs-and-design-decisions)
22. [Advanced System Design Topics](#22-advanced-system-design-topics)
23. [Potential Interview Questions](#23-potential-interview-questions)
24. [Mock System Design Exercises](#24-mock-system-design-exercises)
25. [Additional Study Resources](#25-additional-study-resources)
26. [Final Interview Checklist](#26-final-interview-checklist)

---

# 1. How to Approach the Interview

## Understanding the Interview Format

The interviewer will likely provide a broad problem statement and expect me to design a system from scratch.

Example:

"Design a system that communicates with a satellite."

This is intentionally vague.

The interviewer is evaluating whether I can:
- Identify missing requirements.
- Ask useful clarifying questions.
- Break down a complex problem.
- Identify the major system components.
- Define how components communicate.
- Select appropriate technologies and protocols.
- Identify bottlenecks.
- Design for failures.
- Explain tradeoffs.
- Defend architectural decisions.

The objective isn't to immediately jump into writing code or drawing a complicated architecture.

The objective is to demonstrate structured engineering reasoning.

## Recommended Interview Structure

I should approach the problem in the following order:

1. Clarify the requirements.
2. Establish the scope.
3. Identify functional requirements.
4. Identify non-functional requirements.
5. Define the high-level architecture.
6. Walk through the primary data flows.
7. Define communication protocols and interfaces.
8. Discuss data storage.
9. Discuss reliability and failure handling.
10. Identify bottlenecks and scaling requirements.
11. Discuss security.
12. Explain tradeoffs and potential improvements.

## The Most Important Principle

**Don't design a solution before understanding the problem.**

A system that sends commands to one satellite has very different requirements from a system that manages hundreds of satellites, receives continuous telemetry, and supports multiple ground stations.

The interviewer may intentionally leave requirements ambiguous to see whether I ask the right questions.

---

# 2. Understanding the Problem

## Initial Problem Statement

"Build a system that communicates with a satellite."

Before designing anything, I need to understand what communication actually means in this context.

There are several possible interpretations.

### Scenario A: Ground-to-Satellite Commands

A ground-based operator sends commands to a satellite.

Examples:
- Request satellite status.
- Change an operating configuration.
- Request a particular operation.
- Schedule an action.
- Request diagnostic information.

The satellite receives and processes the command, then returns an acknowledgment or telemetry.

### Scenario B: Satellite-to-Ground Telemetry

The satellite continuously or periodically sends information to a ground system.

Examples:
- Battery status.
- Temperature.
- Position.
- System health.
- Sensor readings.
- Hardware diagnostics.

The ground system receives, processes, stores, and displays the information.

### Scenario C: Bidirectional Communication

The system supports both command delivery and telemetry ingestion.

This is a more complete system and a useful starting point for an interview.

### Scenario D: Satellite Fleet Management

The system communicates with multiple satellites and manages them centrally.

Additional considerations:
- Multiple satellite identities.
- Multiple communication sessions.
- Scheduling.
- Prioritization.
- Ground station availability.
- Fleet-wide monitoring.
- Configuration management.

## Clarifying Questions

I would start by asking questions such as:

**About the satellite:**
1. Are we communicating with one satellite or a fleet?
2. What type of satellite are we communicating with?
3. Is it in low Earth orbit (LEO), medium Earth orbit (MEO), or geostationary orbit (GEO)?
4. Does the satellite continuously communicate with the ground, or only during certain contact windows?
5. Does the satellite have limited onboard processing or storage?

**About communication:**
6. Is communication bidirectional?
7. Are we sending commands, receiving telemetry, or both?
8. Is communication real-time, near-real-time, or asynchronous?
9. How frequently do we communicate?
10. What happens when the satellite is temporarily unreachable?

**About data:**
11. What types of data are being transmitted?
12. How much data does the satellite generate?
13. How large are individual messages?
14. Does the system need to retain historical telemetry?
15. Does data need to arrive in order?

**About reliability:**
16. What happens if a command isn't acknowledged?
17. Can commands be retried?
18. Can commands be executed more than once?
19. What happens if a ground station fails?
20. What happens if the satellite loses communication?

**About users:**
21. Is this operated by one user or multiple operators?
22. Do users need to monitor satellite health?
23. Do users need to issue commands manually?
24. Are there different authorization levels?

## Initial Assumptions

If the interviewer doesn't provide additional information, I would explicitly state my assumptions.

For this study guide, assume:

- The system communicates with multiple satellites.
- Ground operators can issue commands.
- Satellites periodically transmit telemetry.
- Satellites may not always be reachable.
- Communication is bidirectional.
- Ground infrastructure manages communication sessions.
- Commands must be authenticated and authorized.
- Commands should not execute more than once unintentionally.
- Telemetry must be persisted for historical analysis.
- The system should remain operational when individual ground components fail.

These assumptions give us a concrete problem to solve.

---

# 3. Requirements Gathering

Requirements should be divided into two categories:

1. Functional requirements.
2. Non-functional requirements.

Functional requirements describe what the system does.

Non-functional requirements describe how well the system needs to perform.

---

# 4. Functional Requirements

## Primary Requirements

### 1. Send Commands to Satellites

An operator should be able to submit a command targeting a specific satellite.

The system should:
- Authenticate the operator.
- Validate the command.
- Verify the operator's permissions.
- Identify the destination satellite.
- Queue the command if the satellite is unavailable.
- Transmit the command when communication is possible.
- Track its execution status.

### 2. Receive Telemetry

The system must receive telemetry from satellites.

Telemetry may contain:
- Satellite identifier.
- Timestamp.
- Position.
- Battery state.
- Temperature.
- System health.
- Communication status.
- Sensor measurements.

### 3. Track Command Status

The system should track the lifecycle of a command.

Possible states:

```text
CREATED
   |
   v
VALIDATED
   |
   v
QUEUED
   |
   v
TRANSMITTED
   |
   v
RECEIVED
   |
   v
EXECUTING
   |
   v
COMPLETED
```

Additional states:

```text
REJECTED
EXPIRED
FAILED
CANCELLED
UNKNOWN
```

The distinction between transmitted, received, and completed is important.

A successful transmission does not necessarily mean the satellite received the command.

An acknowledgment from the satellite does not necessarily mean the command executed successfully.

### 4. Monitor Satellite Health

Operators should be able to view:
- Current operational status.
- Last communication time.
- Recent telemetry.
- Battery status.
- Temperature.
- Hardware health.
- Communication failures.

### 5. Store Historical Data

The system should retain:
- Commands.
- Command execution results.
- Telemetry.
- Communication sessions.
- Errors.
- System events.

### 6. Support Multiple Satellites

The system should support multiple satellite identities and maintain independent communication state for each satellite.

### 7. Handle Intermittent Connectivity

If a satellite is unreachable:
- Commands should be queued.
- Commands should have expiration policies.
- The system should attempt delivery during future communication opportunities.
- Operators should be able to see pending commands.

## Additional Functional Requirements

[TO BE EXPANDED]

---

# 5. Non-Functional Requirements

## Availability

The ground system should remain operational despite individual component failures.

Questions:
- Can operators still monitor telemetry if one application server fails?
- Can commands still be queued if a ground station is unavailable?
- Is the system designed to tolerate database failures?

## Reliability

Commands and telemetry should not silently disappear.

The system should provide:
- Persistent command storage.
- Delivery tracking.
- Acknowledgments.
- Retry mechanisms.
- Duplicate detection.
- Error handling.

## Latency

Latency is affected by:
- Satellite orbital position.
- Ground station visibility.
- Signal propagation.
- Link bandwidth.
- Scheduling.
- Processing time.
- Queueing delays.

A satellite system cannot necessarily provide continuous low-latency communication.

The system must distinguish between:
- Network latency.
- Ground processing latency.
- Satellite processing latency.
- Waiting time for the next communication opportunity.

## Scalability

The system should be capable of handling:
- Increasing satellite counts.
- Increasing telemetry volume.
- More ground stations.
- More operators.
- More concurrent commands.

## Security

The system must ensure:
- Only authorized users can issue commands.
- Satellites can authenticate ground infrastructure.
- Ground infrastructure can authenticate satellites.
- Commands cannot be modified undetected.
- Sensitive data is protected.

## Durability

Once a command is accepted by the ground system, it should be durably stored before the system reports successful acceptance.

Telemetry should also be persisted according to its retention requirements.

## Observability

The system should provide enough information to understand:
- Where a command is.
- Whether a satellite is reachable.
- Why a communication attempt failed.
- How long messages spend in queues.
- Whether telemetry is delayed or missing.

## Additional Non-Functional Requirements

[TO BE EXPANDED]

---

# 6. System Architecture

## Overview

I would divide the system into several major components.

1. Operator interface.
2. API gateway.
3. Command management service.
4. Command queue.
5. Satellite communication service.
6. Ground station infrastructure.
7. Satellite onboard software.
8. Telemetry ingestion service.
9. Data storage.
10. Monitoring and observability.

## High-Level Architecture

```text
                   OPERATORS
                       |
                       v
                Operator Interface
                       |
                       v
                  API Gateway
                       |
             +---------+---------+
             |                   |
             v                   v
      Command Service      Telemetry API
             |                   ^
             v                   |
       Command Database          |
             |                   |
             v                   |
        Command Queue             |
             |                   |
             v                   |
    Communication Scheduler      |
             |                   |
             v                   |
    Satellite Communication      |
          Service                 |
             |                   |
             v                   |
       Ground Station            |
             |                   |
             v                   |
          SATELLITE               |
             |                   |
             v                   |
       Onboard Software           |
             |                   |
             +-------------------+
                       |
                       v
               Telemetry Data
                       |
                       v
              Ground Station
                       |
                       v
              Telemetry Ingestion
                       |
                       v
                Message Broker
                       |
                       v
             Telemetry Processing
                       |
             +---------+---------+
             |                   |
             v                   v
        Time-Series DB      Object Storage
             |
             v
        Operator Dashboard
```

This is a logical architecture. In a real deployment, some components may be combined, and the ground station may connect to the backend over a separate network.

## Component Responsibilities

### Operator Interface

Provides the user-facing application.

Responsibilities:
- Display satellite status.
- Submit commands.
- Display command lifecycle.
- Display telemetry.
- Show historical information.
- Display alerts.

### API Gateway

Provides an entry point for application clients.

Responsibilities:
- Request routing.
- Authentication.
- Authorization integration.
- Rate limiting.
- Request validation.
- API versioning.

### Command Management Service

Responsible for managing commands.

Responsibilities:
- Validate command requests.
- Check permissions.
- Assign unique command IDs.
- Persist commands.
- Track command state.
- Enforce expiration policies.
- Coordinate command delivery.

### Command Queue

Stores commands awaiting delivery.

Responsibilities:
- Decouple command submission from transmission.
- Buffer commands during outages.
- Support retries.
- Provide delivery scheduling.
- Prevent loss of accepted commands.

### Communication Scheduler

Determines when a satellite can communicate with a ground station.

Responsibilities:
- Track satellite contact opportunities.
- Identify available ground stations.
- Schedule transmission windows.
- Prioritize pending commands.
- Account for link availability.

### Satellite Communication Service

Responsible for the ground-side communication interface.

Responsibilities:
- Establish communication sessions.
- Encode and decode messages.
- Transmit commands.
- Receive acknowledgments.
- Handle communication errors.
- Verify message integrity.
- Manage link state.

### Ground Station

Provides the physical infrastructure for communicating with the satellite.

Responsibilities:
- Transmit signals.
- Receive signals.
- Track or point antennas as required.
- Modulate and demodulate signals.
- Interface with ground networking infrastructure.

### Satellite Onboard Software

Receives and processes messages.

Responsibilities:
- Authenticate incoming commands.
- Validate message formats.
- Check command authorization and safety constraints.
- Execute approved commands.
- Generate acknowledgments.
- Collect telemetry.
- Persist data when disconnected.

### Telemetry Ingestion Service

Receives and processes telemetry.

Responsibilities:
- Validate incoming messages.
- Identify the originating satellite.
- Check message integrity.
- Normalize telemetry.
- Deduplicate messages.
- Persist telemetry.
- Publish events for downstream processing.

### Storage

Stores:
- Satellite metadata.
- Commands.
- Command execution history.
- Telemetry.
- Communication logs.
- Audit records.

## Component Boundaries

[TO BE EXPANDED]

---

# 7. Communication Lifecycle

This is the most important section of the design.

I need to be able to explain how a command travels from an operator to a satellite and how telemetry travels back.

## Flow A: Sending a Command

Imagine an operator wants to send a command to Satellite A.

### Step 1: Operator Submits Command

The operator submits a request through the application.

Example:

```json
{
  "satellite_id": "SAT-001",
  "command_type": "REQUEST_STATUS",
  "parameters": {},
  "expires_at": "2026-12-25T12:00:00Z"
}
```

### Step 2: API Gateway

The API gateway:
- Authenticates the request.
- Applies authorization policies.
- Validates basic request structure.
- Routes the request to the command service.

### Step 3: Command Validation

The command service:
- Verifies the satellite exists.
- Checks operator permissions.
- Validates command parameters.
- Checks command-specific safety constraints.
- Generates a unique command ID.

### Step 4: Persist Command

The command is stored in a database.

This should happen before the system reports that the command has been accepted.

### Step 5: Queue Command

The command is published to a durable queue.

The queue decouples the API from the actual satellite communication process.

This is important because the satellite might not currently be reachable.

### Step 6: Scheduler Checks Availability

The communication scheduler determines:
- Whether the satellite is currently reachable.
- Which ground station is available.
- Whether a communication session can be established.
- Whether the command is still valid.

### Step 7: Ground Station Transmission

The communication service prepares the command for transmission.

The message is serialized, authenticated, protected against modification, and transmitted through the ground station's communication equipment.

### Step 8: Satellite Receives Command

The onboard software:
- Receives the message.
- Verifies integrity and authenticity.
- Checks command identity.
- Validates parameters.
- Checks authorization and operational constraints.

### Step 9: Satellite Acknowledgment

The satellite returns an acknowledgment indicating that the command was received and accepted or rejected.

### Step 10: Command Execution

If accepted, the onboard system executes the command according to its defined semantics.

### Step 11: Execution Result

The satellite reports the execution result.

The ground system updates the command status.

## Flow B: Receiving Telemetry

Imagine Satellite A sends telemetry.

### Step 1: Satellite Collects Data

Onboard software collects telemetry from sensors and subsystems.

### Step 2: Telemetry Serialization

The data is encoded into the agreed message format.

### Step 3: Telemetry Transmission

The satellite transmits the message during an available communication opportunity.

### Step 4: Ground Station Reception

The ground station receives the signal and passes the decoded data into the ground communication system.

### Step 5: Telemetry Ingestion

The ingestion service:
- Identifies the satellite.
- Validates the message.
- Checks integrity.
- Checks timestamps.
- Detects duplicates.
- Normalizes the data.

### Step 6: Persist Telemetry

Telemetry is written to durable storage.

### Step 7: Publish Telemetry Events

The system publishes telemetry events for downstream consumers.

Examples:
- Dashboard updates.
- Alert evaluation.
- Historical analysis.
- Health monitoring.

### Step 8: Display to Operators

Operators can view the latest telemetry and historical information.

## Sequence Diagram

```text
Operator      API       Command Service      Queue      Ground Station      Satellite
   |           |               |                |               |                |
   |--Command->|               |                |               |                |
   |           |--Validate---->|                |               |                |
   |           |               |--Persist       |               |                |
   |           |               |--Publish------>|               |                |
   |<--Accepted|               |                |               |                |
   |           |               |                |               |                |
   |           |               |                |<--Consume-----|                |
   |           |               |                |               |                |
   |           |               |                |               |--Transmit----->|
   |           |               |                |               |                |
   |           |               |                |               |<--ACK-----------|
   |           |               |                |               |                |
   |           |               |<--Update Status|               |                |
   |           |               |                |               |                |
   |           |               |                |               |<--Telemetry----|
   |           |               |                |               |                |
   |           |               |<-----Telemetry Ingestion------------------------|
```

## Important Distinction

There are multiple acknowledgment levels:

1. The API accepted the command.
2. The command was durably queued.
3. The ground station transmitted the command.
4. The satellite received the command.
5. The satellite accepted the command.
6. The satellite completed the command.

These are different events.

The system must not report a command as completed simply because it was transmitted.

## Deeper Technical Details

[TO BE EXPANDED]

---

# 8. Ground Station Infrastructure

## Overview

A ground station provides the physical communication link between ground infrastructure and the satellite.

It bridges software systems and radio-frequency communication equipment.

A ground station is not necessarily one machine. It may contain multiple hardware and software subsystems.

## Major Components

### Antenna System

Responsible for transmitting and receiving radio signals.

Depending on the satellite and ground station design, antennas may need to track the satellite's apparent movement.

### RF Equipment

Radio-frequency equipment handles signal transmission and reception.

### Modem / Baseband Processing

Processes digital information into signals suitable for transmission and converts received signals back into digital information.

### Ground Station Controller

Coordinates communication equipment and exposes interfaces to the software system.

### Network Interface

Connects the ground station to the broader ground infrastructure.

## Ground Station Selection

If multiple ground stations are available, the scheduler can select one based on:

- Satellite visibility.
- Availability.
- Link quality.
- Geographic location.
- Capacity.
- Maintenance status.
- Operational constraints.

## Ground Station Failure

If a ground station fails:
- Mark it unavailable.
- Stop scheduling new sessions through it.
- Preserve queued commands.
- Select another eligible station if available.
- Record the failure.
- Notify operators if necessary.

## Questions to Understand

- What is a ground station?
- What does an antenna do?
- What is RF?
- What is a modem?
- What is modulation?
- What is demodulation?
- What is a communication window?
- What is a link budget?
- What is signal-to-noise ratio?
- What happens when a ground station becomes unavailable?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 9. Satellite Architecture

## Overview

The satellite itself runs onboard software responsible for communication, command processing, telemetry collection, and hardware interaction.

The satellite should not be treated as a passive network endpoint.

It is an independent computing system with its own hardware constraints and failure modes.

## Major Software Components

### Communication Subsystem

Responsible for:
- Receiving messages.
- Transmitting messages.
- Decoding incoming data.
- Encoding outgoing data.
- Detecting communication errors.

### Command Processor

Responsible for:
- Validating commands.
- Checking command identity.
- Checking permissions.
- Enforcing command constraints.
- Dispatching approved operations.

### Telemetry Collector

Collects information from onboard subsystems.

Examples:
- Power system.
- Thermal system.
- Communication subsystem.
- Navigation subsystem.
- Computing hardware.

### Persistent Storage

Stores:
- Pending commands.
- Command execution records.
- Telemetry.
- Operational state.
- Logs.

This is particularly important when the satellite cannot communicate with the ground.

### Health Monitoring

Monitors the state of onboard systems and can report faults to the ground.

### Fault Management

Handles software and hardware failures according to predefined safe operating policies.

## Satellite Resource Constraints

Unlike a typical cloud server, a satellite may have:
- Limited computing resources.
- Limited memory.
- Limited persistent storage.
- Limited power.
- Limited communication bandwidth.
- Restricted opportunities to communicate.
- More difficult maintenance and recovery.

These constraints influence the entire system design.

## Questions to Understand

- Why should the satellite maintain local state?
- What happens if the satellite loses connectivity?
- How should commands be validated onboard?
- What if the satellite reboots during command execution?
- How should telemetry be buffered?
- How should onboard software recover after a fault?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 10. Communication Protocols

## Overview

The system needs a defined protocol for exchanging information between ground infrastructure and the satellite.

The protocol must define:
- Message structure.
- Message identity.
- Message types.
- Serialization.
- Integrity verification.
- Authentication.
- Acknowledgments.
- Error handling.
- Version compatibility.

## Message Structure

A simplified application-level message might look like:

```json
{
  "message_id": "msg-123",
  "satellite_id": "SAT-001",
  "message_type": "COMMAND",
  "sequence_number": 42,
  "timestamp": "2026-12-24T20:00:00Z",
  "payload": {
    "command_type": "REQUEST_STATUS"
  }
}
```

This is a conceptual example, not a recommended on-air protocol.

## Serialization Formats

Possible formats:

### JSON

Advantages:
- Human-readable.
- Easy to debug.
- Widely supported.

Disadvantages:
- More verbose.
- Higher parsing overhead.
- Can be inefficient for constrained links.

### Protocol Buffers

Advantages:
- Compact binary representation.
- Strongly defined schemas.
- Supports schema evolution.
- Efficient serialization and deserialization.

Disadvantages:
- Less human-readable.
- Requires schema management.
- Requires compatible implementations.

### Other Binary Formats

[TO BE EXPANDED]

## Message Identity

Every command should have a unique identifier.

This helps the system:
- Track delivery.
- Match acknowledgments.
- Detect duplicates.
- Maintain execution history.
- Recover after communication interruptions.

## Message Ordering

The system should consider whether messages must be processed in order.

For example, two configuration changes may have dependencies.

Possible mechanisms:
- Sequence numbers.
- Command dependencies.
- Version numbers.
- Ordered queues.
- Explicit state transitions.

## Integrity

The system should be able to detect whether a message was corrupted or modified.

Possible mechanisms:
- Checksums.
- Cryptographic message authentication codes.
- Digital signatures.

A checksum detects certain accidental corruption. It does not establish authenticity.

## Protocol Versioning

Both sides must understand the message format.

The system should support:
- Version identification.
- Backward compatibility where possible.
- Explicit rejection of unsupported versions.
- Controlled schema evolution.

## Questions to Understand

- Why do we need a custom message protocol?
- Why use binary serialization?
- What is Protocol Buffers?
- What is a sequence number?
- What is a message ID?
- What is a checksum?
- What is a cryptographic MAC?
- How do we handle duplicate messages?
- How do we handle out-of-order messages?
- How do we evolve a protocol without breaking older satellites?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 11. Command and Control

## Overview

Command management is one of the most important parts of this system.

Commands represent requests to change or inspect the state of a remote system.

Because communication is unreliable and commands may have important consequences, command execution needs careful tracking and validation.

## Command Lifecycle

```text
             CREATED
                |
                v
             VALIDATED
                |
                v
              QUEUED
                |
                v
            SCHEDULED
                |
                v
           TRANSMITTED
                |
                v
             RECEIVED
                |
                v
             ACCEPTED
                |
                v
            EXECUTING
                |
                v
            COMPLETED
```

Failure states:

```text
REJECTED
EXPIRED
FAILED
CANCELLED
UNKNOWN
```

## Command Metadata

A command should contain:

- Unique command ID.
- Destination satellite ID.
- Command type.
- Parameters.
- Creation timestamp.
- Expiration timestamp.
- Priority.
- Operator identity.
- Authorization context.
- Protocol version.
- Current status.

## Idempotency

One of the biggest challenges is ensuring commands are not unintentionally executed multiple times.

Consider this scenario:

1. Ground system sends command.
2. Satellite receives and executes command.
3. Satellite sends acknowledgment.
4. Acknowledgment is lost.
5. Ground system assumes the command failed.
6. Ground system retries.
7. Satellite receives the same command again.

Without duplicate detection, the command might execute twice.

### Solution

Assign each command a unique identifier.

The satellite maintains a persistent record of processed command IDs.

When a duplicate arrives:
- Detect the existing command ID.
- Do not execute the command again.
- Return the existing execution state or result.

This provides effectively-once execution behavior for appropriately designed commands, assuming the deduplication state is durable and execution is coordinated with state updates.

## Command Expiration

Commands should have expiration policies.

A command that is no longer relevant should not automatically execute the next time the satellite becomes reachable.

For example, a command to request current status may be harmless to execute later, while a time-sensitive configuration operation may no longer be valid.

## Command Prioritization

Commands may have different priorities.

Possible classes:
- Emergency or safety-related.
- Time-sensitive.
- Routine operational.
- Diagnostic.
- Maintenance.

Prioritization must be governed by explicit operational policies.

## Command Dependencies

Some commands may depend on the successful completion of earlier commands.

For example:

```text
Command A
   |
   v
Verify A completed
   |
   v
Command B
   |
   v
Verify B completed
```

The system should avoid executing dependent commands prematurely.

## Questions to Understand

- How do we guarantee a command isn't lost?
- How do we prevent duplicate execution?
- What if an acknowledgment is lost?
- What if the satellite reboots during execution?
- What if a command expires while queued?
- What is idempotency?
- Can we guarantee exactly-once execution?
- How should commands be prioritized?
- How should command state be persisted?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 12. Telemetry and Data Processing

## Overview

Telemetry is information generated by the satellite and transmitted to the ground system.

The ground system must receive, validate, process, store, and expose this information.

## Example Telemetry

```json
{
  "satellite_id": "SAT-001",
  "timestamp": "2026-12-24T20:00:00Z",
  "sequence_number": 1204,
  "telemetry": {
    "battery_voltage": 28.4,
    "temperature": 24.5,
    "operational_status": "HEALTHY"
  }
}
```

## Telemetry Processing Pipeline

```text
Satellite
    |
    v
Ground Station
    |
    v
Telemetry Ingestion
    |
    v
Validation
    |
    v
Normalization
    |
    v
Deduplication
    |
    v
Message Broker
    |
    +-------------------+
    |                   |
    v                   v
Time-Series Storage   Alert Processing
    |
    v
Historical Queries
    |
    v
Operator Dashboard
```

## Message Broker

A message broker decouples telemetry ingestion from downstream consumers.

For example, the ingestion service can publish telemetry events without needing to know which applications consume them.

Possible technologies:
- Apache Kafka.
- RabbitMQ.
- NATS.

Technology selection depends on throughput, durability, ordering, operational complexity, and delivery requirements.

## Telemetry Deduplication

Telemetry messages may be received more than once.

The system can use:
- Satellite ID.
- Message ID.
- Sequence number.
- Timestamp.

to identify duplicate records.

## Out-of-Order Telemetry

Messages may arrive out of order because of:
- Retransmission.
- Buffering.
- Delayed transmission.
- Multiple communication paths.

The system should distinguish between:
- Event time: When the measurement occurred.
- Processing time: When the ground system received or processed it.

This distinction is important for historical analysis.

## Time-Series Databases

Telemetry is often time-series data.

A time-series database is optimized for storing measurements indexed by time.

Potential technologies:
- TimescaleDB.
- InfluxDB.
- VictoriaMetrics.

Other telemetry may be stored in relational databases or object storage.

## Questions to Understand

- What is telemetry?
- Why use a message broker?
- What is a time-series database?
- How do we handle duplicate telemetry?
- How do we handle out-of-order messages?
- What is event time versus processing time?
- How do we detect missing telemetry?
- How do we generate alerts from telemetry?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 13. Distributed Systems Considerations

## Overview

The ground system is a distributed application.

It may consist of multiple services running on separate machines, communicating through network interfaces and message brokers.

This introduces distributed systems challenges.

## Service Communication

Possible communication patterns:

### Synchronous Communication

One service sends a request and waits for a response.

Examples:
- HTTP.
- gRPC.

Advantages:
- Straightforward request/response model.
- Immediate response when available.

Disadvantages:
- Caller depends on receiver availability.
- Latency accumulates across service calls.
- Timeouts and retries require careful handling.

### Asynchronous Communication

One service publishes a message, and another processes it later.

Examples:
- Kafka.
- RabbitMQ.
- NATS.

Advantages:
- Decoupling.
- Buffering.
- Better handling of intermittent service availability.

Disadvantages:
- More complex state management.
- Eventual consistency.
- Duplicate processing.
- More difficult debugging.

## Message Delivery Guarantees

### At-Most-Once

A message is delivered zero or one times.

Duplicates are avoided, but messages may be lost.

### At-Least-Once

A message is retried until acknowledged or otherwise resolved.

Duplicates are possible.

### Exactly-Once

Exactly-once processing is difficult to guarantee across independent systems.

In practice, systems often combine:
- Durable messaging.
- Unique identifiers.
- Idempotent operations.
- Deduplication.
- Transactional state updates.

The goal is to achieve effectively-once business behavior.

## Consistency

The system must decide how current its state needs to be.

For example:
- Command state should be updated as acknowledgments arrive.
- Telemetry dashboards may tolerate some delay.
- Historical telemetry can be processed asynchronously.

## Backpressure

If telemetry arrives faster than the system can process it, queues can grow.

The system needs a strategy for:
- Limiting ingestion.
- Buffering.
- Prioritizing data.
- Applying load shedding where appropriate.
- Scaling consumers.
- Alerting on queue growth.

## Questions to Understand

- What is a distributed system?
- What is synchronous communication?
- What is asynchronous communication?
- What is eventual consistency?
- What is at-least-once delivery?
- What is at-most-once delivery?
- Why is exactly-once delivery difficult?
- What is backpressure?
- What happens if a message consumer crashes?
- How does a consumer resume processing?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 14. Reliability and Fault Tolerance

## Overview

Satellite communication is inherently less reliable and predictable than communication between two servers in the same data center.

The system must be designed to tolerate failures across:
- Ground infrastructure.
- Network connectivity.
- Communication links.
- Satellite hardware.
- Satellite software.
- Storage.
- Application services.

## Reliability Strategies

### Persistent Queues

Commands should remain stored when communication is unavailable.

### Retry Mechanisms

Transient failures can trigger retries.

Retries should use:
- Bounded attempts.
- Exponential backoff.
- Jitter.
- Expiration policies.
- Duplicate detection.

### Redundant Ground Stations

Multiple ground stations can improve availability when geography and satellite visibility allow.

### Database Replication

Replication can improve availability and durability, but consistency and failover behavior must be considered.

### Health Checks

Components should report their operational health.

### Failover

If a component fails, another eligible component should take over where possible.

## Failure Detection

A component may be considered unhealthy when:
- Heartbeats stop arriving.
- Requests repeatedly time out.
- Error rates exceed thresholds.
- Health checks fail.
- Resource usage becomes excessive.

A missed heartbeat does not always prove a component is dead. It may be temporarily unreachable.

## Recovery

The system should know how to recover from:
- Application restart.
- Ground station outage.
- Satellite reboot.
- Database failover.
- Network interruption.
- Message broker interruption.

## Questions to Understand

- What is fault tolerance?
- What is redundancy?
- What is failover?
- What is a health check?
- What is a heartbeat?
- What is exponential backoff?
- What is jitter?
- How do we recover queued commands after a restart?
- How do we detect a failed satellite?
- How do we distinguish a failure from temporary unreachability?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 15. Intermittent Connectivity

## Overview

This is one of the most important differences between satellite communication and traditional cloud applications.

A satellite may not be continuously reachable from a particular ground station.

Connectivity depends on orbital position, visibility, ground infrastructure, and link availability.

The system must therefore support communication that is delayed and intermittent.

## Store-and-Forward Architecture

Instead of requiring an immediate response, the system can persist messages until communication becomes possible.

Example:

```text
Operator
   |
   v
Command API
   |
   v
Persistent Command Queue
   |
   v
Wait for Communication Window
   |
   v
Ground Station
   |
   v
Satellite
```

The satellite can also buffer telemetry locally:

```text
Satellite Sensors
       |
       v
Telemetry Collector
       |
       v
Onboard Storage
       |
       v
Wait for Communication Window
       |
       v
Transmit Telemetry
       |
       v
Ground System
```

## Delay-Tolerant Networking

Delay-Tolerant Networking (DTN) is designed for environments where end-to-end connectivity may not be continuously available.

It supports store-and-forward communication between network nodes.

The Bundle Protocol is one example of a protocol designed for DTN environments.

## Important Considerations

- Messages may be delayed.
- Acknowledgments may arrive much later.
- Messages may expire.
- Storage capacity may be limited.
- Message ordering may be disrupted.
- The system may have to prioritize which data to transmit.

## Questions to Understand

- Why can't we assume continuous connectivity?
- What is store-and-forward?
- What is Delay-Tolerant Networking?
- What is the Bundle Protocol?
- How should commands be queued?
- How should telemetry be buffered?
- What happens when onboard storage fills up?
- How should stale commands be handled?
- How do we prioritize messages during limited connectivity?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 16. Security

## Overview

A satellite communication system needs to protect both the ground infrastructure and the satellite.

An attacker who can impersonate a ground system or modify commands could compromise the integrity of the system.

Security must be enforced at multiple layers.

## Authentication

The system needs to verify the identity of:
- Operators.
- Ground services.
- Ground stations.
- Satellites.

## Authorization

Authentication answers:

"Who are you?"

Authorization answers:

"What are you allowed to do?"

Different operators and services should have different permissions.

## Message Integrity

Commands should be protected against unauthorized modification.

Possible mechanisms:
- Cryptographic message authentication codes.
- Digital signatures.
- Authenticated encryption.

## Encryption

Sensitive information should be protected while stored and transmitted.

Potential mechanisms:
- TLS for ground network communication.
- Authenticated encryption for application messages.
- Encryption at rest.

The appropriate mechanism for the satellite link depends on the communication system and threat model.

## Replay Protection

An attacker might capture an old valid command and attempt to transmit it again.

Possible defenses:
- Unique message IDs.
- Sequence numbers.
- Timestamps.
- Expiration times.
- Nonces.
- Persistent duplicate detection.

## Key Management

The system must manage cryptographic keys securely.

Considerations:
- Key provisioning.
- Key rotation.
- Key revocation.
- Secure storage.
- Device identity.
- Recovery from compromised credentials.

## Audit Logging

The system should record:
- Who issued a command.
- What command was issued.
- When it was issued.
- Which satellite was targeted.
- Whether it was authorized.
- Whether it was accepted.
- Whether it executed successfully.

## Questions to Understand

- How do we authenticate a satellite?
- How do we authenticate a ground station?
- How do we prevent command spoofing?
- How do we prevent replay attacks?
- What is mutual authentication?
- What is a digital signature?
- What is a MAC?
- What is authenticated encryption?
- How should keys be rotated?
- Why is audit logging important?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 17. Data Storage and Databases

## Overview

Different types of information have different storage requirements.

I would not automatically put every type of data into the same database.

## Relational Database

Useful for:
- Satellite metadata.
- Operator accounts.
- Command records.
- Command state.
- Authorization information.
- Audit records.

Possible technologies:
- PostgreSQL.
- MySQL.

## Time-Series Database

Useful for:
- Temperature measurements.
- Battery readings.
- Position history.
- Hardware metrics.
- Periodic telemetry.

Possible technologies:
- TimescaleDB.
- InfluxDB.

## Object Storage

Useful for:
- Large telemetry payloads.
- Files.
- Sensor data.
- Historical archives.
- Large binary artifacts.

Possible technologies:
- S3-compatible object storage.

## Message Broker

Useful for:
- Telemetry events.
- Command delivery events.
- Asynchronous processing.
- Decoupling services.

Possible technologies:
- Kafka.
- RabbitMQ.
- NATS.

## Example Database Tables

### Satellites

| Column | Type |
|---|---|
| satellite_id | UUID |
| name | VARCHAR |
| status | VARCHAR |
| orbit_type | VARCHAR |
| created_at | TIMESTAMP |
| last_contact_at | TIMESTAMP |

### Commands

| Column | Type |
|---|---|
| command_id | UUID |
| satellite_id | UUID |
| command_type | VARCHAR |
| payload | JSON/BINARY |
| status | VARCHAR |
| created_at | TIMESTAMP |
| expires_at | TIMESTAMP |
| completed_at | TIMESTAMP |

### Telemetry

| Column | Type |
|---|---|
| telemetry_id | UUID |
| satellite_id | UUID |
| sequence_number | BIGINT |
| event_timestamp | TIMESTAMP |
| received_timestamp | TIMESTAMP |
| payload | JSON/BINARY |

## Data Retention

Different data may need different retention policies.

For example:
- Recent telemetry may be queried frequently.
- Historical telemetry may be archived.
- Command audit records may need longer retention.
- Temporary operational logs may have shorter retention.

## Questions to Understand

- Why use a relational database?
- Why use a time-series database?
- When would you use object storage?
- How would you index telemetry?
- How would you partition large datasets?
- How would you retain historical information?
- How do you avoid duplicate records?
- How do you ensure command state is durable?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 18. Scalability and Performance

## Overview

As the system grows, the number of satellites, ground stations, operators, and telemetry messages may increase.

The architecture should scale without requiring every component to be redesigned.

## Horizontal Scaling

Multiple instances of a stateless service can process requests simultaneously.

For example:

```text
             Load Balancer
                   |
        +----------+----------+
        |          |          |
        v          v          v
      API 1      API 2      API 3
```

## Scaling Telemetry Ingestion

Telemetry ingestion can be scaled by:
- Partitioning messages by satellite ID.
- Running multiple consumers.
- Increasing broker capacity.
- Separating ingestion from processing.
- Batching database writes.

## Scaling Command Processing

Command processing can be scaled by:
- Partitioning work by satellite.
- Using independent workers.
- Managing per-satellite ordering.
- Scheduling communication sessions independently.

## Partitioning

Partitioning divides data or workload across multiple systems.

For example, telemetry can be partitioned by satellite ID or time.

Considerations:
- Even distribution.
- Hot partitions.
- Ordering requirements.
- Rebalancing.
- Failure recovery.

## Backpressure

The system should prevent downstream components from being overwhelmed.

For example, if telemetry ingestion is faster than database writes, messages should be buffered and consumers should apply controlled processing rates.

## Performance Metrics

Important metrics include:
- Commands submitted per second.
- Commands transmitted per second.
- Command completion latency.
- Telemetry ingestion rate.
- Telemetry processing latency.
- Queue depth.
- Message loss rate.
- Ground station utilization.
- Satellite contact availability.

## Questions to Understand

- How would you scale to thousands of satellites?
- How would you process millions of telemetry messages?
- How would you partition the message broker?
- What happens if one satellite generates significantly more telemetry?
- How would you prevent queue buildup?
- What are the system bottlenecks?
- How would you improve command delivery latency?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 19. Monitoring and Observability

## Overview

A distributed satellite communication system needs visibility into both software components and communication infrastructure.

Without observability, it can be difficult to distinguish between:
- Satellite failure.
- Ground station failure.
- Network failure.
- Application failure.
- Delayed communication.
- Incorrect telemetry.

## Metrics

Examples:

### Command Metrics
- Commands submitted.
- Commands queued.
- Commands transmitted.
- Commands completed.
- Commands failed.
- Average command completion time.

### Telemetry Metrics
- Messages received.
- Messages processed.
- Messages rejected.
- Telemetry delay.
- Missing sequence numbers.
- Queue depth.

### Infrastructure Metrics
- CPU utilization.
- Memory usage.
- Disk usage.
- Network throughput.
- Service availability.
- Database latency.

### Communication Metrics
- Last successful contact.
- Link availability.
- Signal quality metrics where exposed.
- Transmission errors.
- Communication session duration.

## Logs

Logs should provide contextual information about:
- Command lifecycle.
- Message processing.
- Authentication failures.
- Ground station failures.
- Satellite communication sessions.
- Application errors.

## Distributed Tracing

Distributed tracing allows a request to be followed across multiple services.

For example:

```text
API Gateway
    |
    v
Command Service
    |
    v
Database
    |
    v
Message Broker
    |
    v
Communication Service
    |
    v
Ground Station
```

A trace ID can help correlate software-side operations.

A command ID should also be used to correlate events throughout the command lifecycle.

## Alerts

Examples:
- Satellite has not communicated within its expected interval.
- Command queue exceeds a threshold.
- Ground station unavailable.
- Telemetry processing falling behind.
- Database unavailable.
- Command failure rate increasing.

## Questions to Understand

- What is observability?
- What is the difference between logs, metrics, and traces?
- What is distributed tracing?
- How would you debug a command that never completed?
- How would you detect a missing satellite?
- What metrics indicate a bottleneck?
- How would you detect telemetry ingestion delays?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 20. Failure Scenarios

The interviewer may introduce failures after I present the initial architecture.

I should be prepared to explain how the system responds.

## Scenario 1: Satellite Is Unreachable

**Problem:**

An operator submits a command, but the satellite is not currently reachable.

**Expected behavior:**

1. Validate the command.
2. Persist the command.
3. Place it in a durable queue.
4. Mark it as pending.
5. Wait for an eligible communication opportunity.
6. Recheck expiration and authorization requirements.
7. Transmit when possible.
8. Track acknowledgment and execution.

## Scenario 2: Ground Station Fails

**Problem:**

The ground station becomes unavailable during a communication session.

**Expected behavior:**

- Detect the failure.
- Stop scheduling work through that station.
- Preserve pending messages.
- Reconcile uncertain in-flight commands.
- Select another eligible station when available.
- Avoid blindly retransmitting commands that may already have executed.

## Scenario 3: Command Is Received but Acknowledgment Is Lost

**Problem:**

The satellite receives and executes a command, but the ground system never receives the acknowledgment.

**Expected behavior:**

- Ground system identifies the command as having an uncertain outcome.
- Retry or query status according to command semantics.
- Satellite checks the unique command ID.
- Satellite avoids executing the same command again.
- Satellite returns the known command status.

## Scenario 4: Satellite Reboots During Execution

**Problem:**

The satellite loses power or restarts while processing a command.

**Expected behavior:**

- Recover persistent execution records.
- Determine whether the command completed.
- Resume, reconcile, or report an uncertain state.
- Avoid unintentionally repeating non-idempotent actions.

## Scenario 5: Telemetry Arrives Out of Order

**Problem:**

Telemetry messages are received in a different order than they were generated.

**Expected behavior:**

- Preserve event timestamps.
- Use sequence numbers where appropriate.
- Store receipt timestamps separately.
- Reorder data for downstream processing when necessary.
- Avoid assuming arrival order equals generation order.

## Scenario 6: Telemetry Queue Becomes Backed Up

**Problem:**

The system receives data faster than consumers can process it.

**Expected behavior:**

- Monitor queue depth.
- Scale consumers where possible.
- Apply backpressure.
- Prioritize important messages.
- Preserve data durability.
- Alert operators when delays become significant.

## Scenario 7: Database Becomes Unavailable

**Problem:**

The application cannot persist commands or telemetry.

**Expected behavior:**

- Do not falsely report durable acceptance.
- Use available durable buffering where supported.
- Retry according to controlled policies.
- Recover database availability.
- Reconcile buffered data.
- Maintain auditability.

## Scenario 8: Duplicate Telemetry

**Problem:**

A satellite retransmits a message that was already received.

**Expected behavior:**

- Identify the message using its unique identity.
- Detect the duplicate.
- Avoid double-counting it.
- Record duplicate delivery if operationally useful.

## Scenario 9: Command Expires in Queue

**Problem:**

A command becomes invalid before the next communication opportunity.

**Expected behavior:**

- Check expiration before transmission.
- Mark the command expired.
- Do not transmit it.
- Notify the operator.

## Scenario 10: Ground Network Becomes Disconnected

**Problem:**

Ground station infrastructure loses connectivity to the central application.

**Expected behavior:**

- Buffer data locally when possible.
- Preserve command state.
- Reconnect when connectivity returns.
- Reconcile messages using unique identifiers.
- Detect duplicates and gaps.

## Additional Failure Scenarios

[TO BE EXPANDED]

---

# 21. Tradeoffs and Design Decisions

System design is not about finding one universally correct architecture.

It is about selecting an architecture that satisfies the requirements while understanding the costs.

## Synchronous vs. Asynchronous Communication

| Synchronous | Asynchronous |
|---|---|
| Immediate request/response | Decoupled processing |
| Easier request flow | Better buffering |
| Caller waits | Caller can continue |
| Tight coupling | Loose coupling |
| Sensitive to timeouts | Requires state management |

**Potential decision:** Use synchronous APIs for operator interactions and asynchronous messaging for command delivery and telemetry processing.

## SQL vs. NoSQL

| SQL | NoSQL |
|---|---|
| Structured schemas | Flexible data models |
| Strong relational capabilities | Different scaling and access patterns |
| Transactions | Varies by database |
| Complex relational queries | Often optimized for specific access patterns |

**Potential decision:** Use a relational database for command state and metadata, and a time-series or specialized storage solution for high-volume telemetry.

## Push vs. Pull

### Push

A component sends data to another component when an event occurs.

### Pull

A component periodically requests data.

**Potential decision:** Use event-driven telemetry ingestion, while using scheduled communication sessions for satellite contact.

## Single Ground Station vs. Multiple Ground Stations

Single:
- Simpler architecture.
- Lower infrastructure complexity.
- Single point of failure.

Multiple:
- Improved availability.
- More scheduling flexibility.
- Higher infrastructure and coordination complexity.

## Strong Consistency vs. Eventual Consistency

Strong consistency may be important for command authorization and command state transitions.

Eventual consistency may be acceptable for dashboards and historical telemetry processing.

## Additional Tradeoffs

[TO BE EXPANDED]

---

# 22. Advanced System Design Topics

This section is reserved for topics that may come up during deeper architectural discussions.

## Networking

- [ ] TCP vs. UDP.
- [ ] QUIC.
- [ ] IP routing.
- [ ] NAT.
- [ ] MTU.
- [ ] Packet loss.
- [ ] Retransmission.
- [ ] Congestion control.
- [ ] Network latency.
- [ ] Bandwidth.
- [ ] Signal-to-noise ratio.
- [ ] Link budget.
- [ ] Radio-frequency communication.
- [ ] Modulation and demodulation.

## Distributed Systems

- [ ] CAP theorem.
- [ ] Eventual consistency.
- [ ] Leader election.
- [ ] Distributed locking.
- [ ] Consensus algorithms.
- [ ] Replication.
- [ ] Partitioning.
- [ ] Message ordering.
- [ ] Exactly-once processing.
- [ ] Idempotency.
- [ ] Event sourcing.
- [ ] CQRS.
- [ ] Backpressure.

## Storage

- [ ] Database indexing.
- [ ] Database partitioning.
- [ ] Write-ahead logs.
- [ ] Replication.
- [ ] Transactions.
- [ ] Time-series databases.
- [ ] Object storage.
- [ ] Data retention.

## Satellite Communication

- [ ] LEO vs. MEO vs. GEO.
- [ ] Satellite contact windows.
- [ ] Ground station scheduling.
- [ ] Store-and-forward.
- [ ] Delay-Tolerant Networking.
- [ ] Bundle Protocol.
- [ ] Onboard storage.
- [ ] Link availability.
- [ ] Communication constraints.

## Reliability

- [ ] Retry strategies.
- [ ] Exponential backoff.
- [ ] Circuit breakers.
- [ ] Health checks.
- [ ] Heartbeats.
- [ ] Failover.
- [ ] Redundancy.
- [ ] Recovery after restart.
- [ ] Disaster recovery.

## Security

- [ ] Mutual authentication.
- [ ] Digital signatures.
- [ ] Message authentication codes.
- [ ] Encryption.
- [ ] Replay protection.
- [ ] Key rotation.
- [ ] Certificate management.
- [ ] Audit logging.

## Advanced Topics

[TO BE EXPANDED]

---

# 23. Potential Interview Questions

These are questions I should be able to answer after preparing the system.

## Requirements and Architecture

1. How would you approach designing a satellite communication system?
2. What questions would you ask before starting?
3. What are the major components?
4. Why separate command processing from telemetry processing?
5. Why use a message broker?
6. Why have a separate communication scheduler?
7. What are the most important non-functional requirements?
8. What assumptions are you making?

## Communication

9. How does a command travel from an operator to a satellite?
10. How does telemetry travel from a satellite to the ground?
11. What happens when a satellite isn't reachable?
12. How do ground stations communicate with the central backend?
13. What is a communication window?
14. How would you schedule communication with multiple satellites?
15. How do you handle limited bandwidth?
16. How do you prioritize messages?

## Reliability

17. How do you ensure commands aren't lost?
18. How do you prevent duplicate command execution?
19. What happens if an acknowledgment is lost?
20. What happens if a satellite reboots?
21. What happens if a ground station fails?
22. What happens if the database becomes unavailable?
23. How do you recover from a network interruption?
24. How do you distinguish a failed satellite from an unreachable satellite?

## Distributed Systems

25. Why use asynchronous messaging?
26. What is eventual consistency?
27. What is exactly-once processing?
28. How do you handle message ordering?
29. What is idempotency?
30. How do you prevent duplicate telemetry?
31. How do you scale telemetry ingestion?
32. How do you handle backpressure?

## Data and Storage

33. What database would you choose?
34. How would you store telemetry?
35. How would you store commands?
36. How would you query historical telemetry?
37. How would you partition the data?
38. How would you implement retention policies?

## Security

39. How do you authenticate satellites?
40. How do you authenticate ground infrastructure?
41. How do you prevent unauthorized commands?
42. How do you prevent replay attacks?
43. How do you manage cryptographic keys?
44. How do you audit command execution?

## Performance

45. How would you reduce command delivery latency?
46. What are the major system bottlenecks?
47. How would you scale to thousands of satellites?
48. How would you handle a sudden increase in telemetry volume?
49. How would you measure system performance?
50. How would you improve system availability?

## Advanced Reasoning

51. What if the satellite receives a command but the ground system never gets an acknowledgment?
52. What if two ground stations attempt to communicate with the same satellite?
53. What if telemetry is received in the wrong order?
54. What if the command queue grows indefinitely?
55. What if a satellite has very limited onboard storage?
56. What if the ground station loses its connection to the backend?
57. What if the satellite's clock is incorrect?
58. How would you handle a software upgrade across an entire fleet?
59. How would you recover after a prolonged communications outage?
60. What architectural decisions would you change if the number of satellites increased by 100x?

---

# 24. Mock System Design Exercises

Use these exercises to practice adapting the architecture to changing requirements.

## Exercise 1: Single Satellite

**Prompt:**

Design a system that sends commands to one satellite and receives telemetry.

Focus:
- Basic architecture.
- Command lifecycle.
- Telemetry ingestion.
- Basic persistence.
- Communication failures.

**My Design:**

[TO BE FILLED]

## Exercise 2: Satellite Fleet

**Prompt:**

Extend the system to support 1,000 satellites.

Focus:
- Horizontal scaling.
- Satellite identification.
- Command scheduling.
- Message partitioning.
- Database scalability.

**My Design:**

[TO BE FILLED]

## Exercise 3: Intermittent Connectivity

**Prompt:**

The satellite is only reachable during periodic communication windows.

Focus:
- Persistent queues.
- Store-and-forward.
- Command expiration.
- Local buffering.
- Retry mechanisms.

**My Design:**

[TO BE FILLED]

## Exercise 4: High-Volume Telemetry

**Prompt:**

Each satellite generates a large amount of telemetry data.

Focus:
- Ingestion pipeline.
- Message brokers.
- Time-series databases.
- Backpressure.
- Data retention.

**My Design:**

[TO BE FILLED]

## Exercise 5: Highly Reliable Command Delivery

**Prompt:**

Commands must not be lost or unintentionally executed twice.

Focus:
- Durable storage.
- Unique command IDs.
- Acknowledgments.
- Idempotency.
- Recovery.
- Command state machines.

**My Design:**

[TO BE FILLED]

## Exercise 6: Multiple Ground Stations

**Prompt:**

The system has multiple geographically distributed ground stations.

Focus:
- Ground station selection.
- Scheduling.
- Failover.
- Session management.
- Geographic availability.

**My Design:**

[TO BE FILLED]

## Exercise 7: Security-Critical Communication

**Prompt:**

Only authorized operators and authenticated ground systems should be able to issue commands.

Focus:
- Authentication.
- Authorization.
- Message integrity.
- Replay protection.
- Key management.
- Auditability.

**My Design:**

[TO BE FILLED]

---

# 25. Additional Study Resources

## Distributed Systems

- [Designing Data-Intensive Applications – Martin Kleppmann](https://dataintensive.net/)
- [MIT 6.5840 Distributed Systems](https://pdos.csail.mit.edu/6.824/)
- [The System Design Primer](https://github.com/donnemartin/system-design-primer)

## Networking

- [Beej's Guide to Network Programming](https://beej.us/guide/bgnet/)
- [Cloudflare Learning Center](https://www.cloudflare.com/learning/)
- [Computer Networking: A Top-Down Approach](https://gaia.cs.umass.edu/kurose_ross/index.php)

## Messaging and Streaming

- [Apache Kafka Documentation](https://kafka.apache.org/documentation/)
- [RabbitMQ Documentation](https://www.rabbitmq.com/docs)
- [NATS Documentation](https://docs.nats.io/)

## Satellite and Delay-Tolerant Networking

- [NASA – Delay/Disruption Tolerant Networking](https://www.nasa.gov/technology/delay-disruption-tolerant-networking/)
- [RFC 9171 – Bundle Protocol Version 7](https://www.rfc-editor.org/rfc/rfc9171)
- [NASA – Space Communications and Navigation](https://www.nasa.gov/space-communications-navigation-scan/)

## Databases and Storage

- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Timescale Documentation](https://docs.timescale.com/)
- [Redis Documentation](https://redis.io/docs/latest/)

---

# 26. Final Interview Checklist

## Problem Definition

- [ ] Clarify what communication means.
- [ ] Determine whether communication is bidirectional.
- [ ] Determine the number of satellites.
- [ ] Understand the communication frequency.
- [ ] Understand data types and volumes.
- [ ] Identify connectivity constraints.
- [ ] Establish reliability requirements.

## Architecture

- [ ] Identify all major components.
- [ ] Explain component responsibilities.
- [ ] Draw the high-level architecture.
- [ ] Explain how services communicate.
- [ ] Explain the ground station's role.
- [ ] Explain the satellite's role.

## Command Processing

- [ ] Explain the command lifecycle.
- [ ] Explain durable command storage.
- [ ] Explain command queuing.
- [ ] Explain acknowledgments.
- [ ] Explain duplicate detection.
- [ ] Explain idempotency.
- [ ] Explain command expiration.

## Telemetry

- [ ] Explain the telemetry pipeline.
- [ ] Explain message serialization.
- [ ] Explain ingestion.
- [ ] Explain deduplication.
- [ ] Explain out-of-order data.
- [ ] Explain telemetry storage.
- [ ] Explain historical queries.

## Distributed Systems

- [ ] Explain synchronous vs. asynchronous communication.
- [ ] Explain message brokers.
- [ ] Explain delivery guarantees.
- [ ] Explain eventual consistency.
- [ ] Explain backpressure.
- [ ] Explain retries.
- [ ] Explain fault tolerance.

## Reliability and Security

- [ ] Explain ground station failure recovery.
- [ ] Explain satellite disconnection handling.
- [ ] Explain database failure handling.
- [ ] Explain authentication.
- [ ] Explain authorization.
- [ ] Explain message integrity.
- [ ] Explain replay protection.
- [ ] Explain key management.

## Performance

- [ ] Identify system bottlenecks.
- [ ] Explain horizontal scaling.
- [ ] Explain telemetry partitioning.
- [ ] Explain command prioritization.
- [ ] Explain communication scheduling.
- [ ] Explain observability.

---

# Final Goal

I should be able to take the broad prompt:

**"Design a system that communicates with a satellite."**

And independently:

1. Ask the right clarifying questions.
2. Establish reasonable assumptions.
3. Design a complete high-level architecture.
4. Explain the command and telemetry data flows.
5. Justify the communication and storage technologies.
6. Handle intermittent connectivity.
7. Explain how the system recovers from failures.
8. Discuss security and reliability.
9. Identify bottlenecks and scaling requirements.
10. Defend my architectural decisions and discuss tradeoffs.

The goal is not to memorize one satellite architecture.

The goal is to demonstrate that I can take an ambiguous engineering problem, decompose it into manageable components, design a working system, and reason through the difficult parts.