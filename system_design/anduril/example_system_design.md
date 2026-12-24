# Satellite Communication System Design Interview

## 1. Understand the Problem

**Interviewer:** Design a system that communicates with a satellite.

The first thing I would do is clarify the scope. I wouldn't immediately start drawing services or databases because "communicates with a satellite" is a broad problem.

### Questions to ask

1. Are we designing a system that sends commands to satellites, receives telemetry, or both?
2. Are we responsible for the physical communication infrastructure, including antennas and radio hardware, or just the software system?
3. How many satellites should the system support?
4. Do satellites have continuous connectivity, or do they communicate with ground stations only during scheduled passes?
5. Are commands time-sensitive?
6. Does the system need to support multiple operators or applications sending commands?
7. What happens if a command cannot be delivered immediately?

### Establish assumptions

If the interviewer leaves the requirements open-ended, I would establish reasonable assumptions:

"For this design, I'll assume we're supporting a fleet of hundreds of satellites. Each satellite communicates with Earth through ground stations during intermittent communication windows. We need to send commands reliably, receive telemetry, and provide operators with visibility into the satellite's state."

I would also clarify that I'm designing the software infrastructure responsible for coordinating communication, not the satellite's radio hardware or the physics of the communication link.

### Define the two primary workflows

**Command uplink:**

Send commands from Earth to satellites and track their delivery and execution.

**Telemetry downlink:**

Receive data from satellites, process it, store it, and make it available to operators.

These workflows have different requirements:

- Commands prioritize reliability, authorization, ordering, and duplicate prevention.
- Telemetry prioritizes throughput, buffering, processing, and historical storage.

---

## 2. Define Functional Requirements

I would explain:

"I'd like to separate functional requirements from nonfunctional requirements so that the architecture is driven by what the system actually needs to accomplish."

### Functional requirements

| Requirement | Description |
|---|---|
| Command creation | Operators can create commands for a satellite. |
| Command validation | Commands are checked for authorization, parameters, and validity. |
| Command scheduling | Commands can be scheduled for future transmission windows. |
| Command delivery | Commands are transmitted through available ground stations. |
| Command tracking | Operators can see whether commands are queued, transmitted, acknowledged, or executed. |
| Telemetry ingestion | Receive telemetry from satellites. |
| Telemetry processing | Decode, validate, and interpret incoming telemetry. |
| State tracking | Maintain the latest known state of each satellite. |
| Historical data | Store telemetry and command history. |
| Alerts | Notify operators about important failures or abnormal conditions. |

The two main workflows are sending commands to satellites and receiving telemetry from them.

I would pay particular attention to command delivery because intermittent connectivity creates interesting distributed-systems challenges.

---

## 3. Define Nonfunctional Requirements

These requirements influence the architecture and technology choices.

### Reliability

Commands must not silently disappear.

If a satellite is temporarily unreachable, commands should remain stored until communication becomes available.

Telemetry that has already been received should also be durably stored so that a processing failure does not result in data loss.

### Availability

The ground infrastructure should continue operating if individual services or ground stations fail.

For example, if one ground station becomes unavailable, the system should be able to use another station when coverage and scheduling permit.

### Latency

We need to distinguish between application latency and physical communication latency.

- Command creation should be responsive.
- Commands should be transmitted as soon as an appropriate communication opportunity exists.
- Telemetry should be processed promptly after reception.

We cannot guarantee immediate satellite communication if the satellite is outside ground-station coverage.

### Scalability

The system should support increasing numbers of:

- Satellites
- Ground stations
- Commands
- Telemetry messages
- Operators and external applications

### Security

Only authorized users and services should be able to issue commands.

Communication should be authenticated and protected against tampering and replay.

### Durability

Commands and received telemetry should survive application crashes and infrastructure failures.

**Important:** Do not promise real-time communication without knowing the satellite's connectivity constraints. Physical communication windows determine what is possible.

---

## 4. Estimate Scale

I wouldn't spend too much time on estimates unless the interviewer asks, but I'd establish rough numbers to influence the architecture.

Assume:

- 500 satellites
- Each satellite sends 10 telemetry messages per second while connected.
- Each telemetry message averages 1 KB.
- Each satellite receives 5 commands per hour on average.

### Telemetry ingestion

Messages per second:

\[
500 \times 10 = 5{,}000 \text{ messages/sec}
\]

Data throughput:

\[
5{,}000 \times 1\text{ KB} = 5\text{ MB/sec}
\]

Daily storage:

\[
5 \times 86{,}400 = 432{,}000\text{ MB}
\]

Approximately 432 GB per day before replication, indexing, and compression.

Actual ingestion will be bursty because satellites may transmit during overlapping communication windows.

### Command volume

\[
500 \times 5 = 2{,}500 \text{ commands/hour}
\]

Command processing is relatively low volume compared to telemetry.

This suggests that command processing is more concerned with correctness and reliability than raw throughput.

### Conclusion

"The command and telemetry paths have very different workloads. I'd optimize the command path for durability and correct state transitions, and the telemetry path for ingestion throughput and efficient storage."

---

## 5. Design the High-Level Architecture

Now that the requirements are established, I would draw the major components.

I would avoid immediately designing every service in detail. First, I want the interviewer to understand the overall system.

### Architecture diagram

```text
                    OPERATORS / APPLICATIONS
                              |
                              v
                        API GATEWAY
                   Authentication / Authorization
                              |
                 +------------+------------+
                 |                         |
                 v                         v
          COMMAND SERVICE           TELEMETRY SERVICE
                 |                         ^
                 v                         |
          COMMAND DATABASE          TELEMETRY PIPELINE
                 |                         ^
                 v                         |
          COMMAND QUEUE              MESSAGE BROKER
                 |                         ^
                 v                         |
          COMMAND SCHEDULER          TELEMETRY PROCESSOR
                 |                         ^
                 v                         |
          GROUND STATION INTERFACE <--------+
                 |
                 v
            GROUND STATIONS
                 |
                 v
              SATELLITES
```

This diagram is intentionally simplified. The command and telemetry paths have separate responsibilities, but they share ground station infrastructure and satellite communication links.

### Component responsibilities

**1. API Gateway**

- Provides a single entry point for external applications.
- Authenticates incoming requests.
- Performs authorization checks or delegates them to an authorization service.
- Applies rate limiting.
- Routes requests to the appropriate service.

**2. Command Service**

- Accepts command requests.
- Validates command parameters.
- Checks whether the user is authorized to control the target satellite.
- Creates a persistent command record.
- Publishes commands for scheduling and transmission.
- Tracks command status.

**3. Command Database**

Stores:

- Command ID
- Satellite ID
- Command type
- Command parameters
- Creation timestamp
- Scheduled execution time
- Priority
- Current status
- Expiration time
- Acknowledgment information

**4. Command Queue**

- Holds commands waiting to be scheduled or transmitted.
- Decouples command creation from command delivery.
- Provides durable buffering.
- Allows multiple workers to process commands.

**5. Command Scheduler**

- Determines when a satellite is reachable.
- Selects an appropriate ground station.
- Determines whether the command can be transmitted during an upcoming communication window.
- Accounts for command priority and expiration.
- Dispatches eligible commands.

**6. Ground Station Interface**

- Communicates with ground station software.
- Sends commands to the appropriate station.
- Receives transmission results.
- Receives telemetry from ground stations.
- Handles communication failures and connection state.

**7. Telemetry Service**

- Receives incoming telemetry.
- Validates message structure and source.
- Publishes telemetry to the processing pipeline.

**8. Telemetry Processor**

- Decodes telemetry.
- Validates data.
- Updates the latest known satellite state.
- Publishes events for alerting and other downstream systems.
- Persists historical telemetry.

**9. Message Broker**

- Decouples producers and consumers.
- Buffers bursts of telemetry.
- Supports asynchronous processing.
- Allows multiple independent consumers to process the same data.

---

## 6. Design the Command Workflow

This is where I would go deeper because reliable command delivery is one of the most interesting parts of the problem.

### Step 1: Operator creates a command

An operator sends a request:

```http
POST /satellites/sat-42/commands
```

Example payload:

```json
{
  "command_type": "ADJUST_ORIENTATION",
  "parameters": {
    "angle": 15
  },
  "priority": "HIGH",
  "scheduled_time": null
}
```

The API Gateway authenticates the operator and forwards the request to the Command Service.

### Step 2: Validate the command

The Command Service checks:

- Does the satellite exist?
- Is the operator authorized to control it?
- Is the command type supported?
- Are the parameters valid?
- Is the satellite in a state where this command is allowed?
- Does the command conflict with another operation?
- Is the requested execution time valid?

The command should be rejected before entering the transmission pipeline if it is invalid.

For safety-critical commands, validation should include applicable operational constraints and possibly an approval workflow.

### Step 3: Persist the command

Generate a unique command ID.

Example:

```json
{
  "command_id": "cmd-123",
  "satellite_id": "sat-42",
  "command_type": "ADJUST_ORIENTATION",
  "status": "QUEUED",
  "priority": "HIGH",
  "created_at": "2026-12-24T14:00:00Z"
}
```

Store the command in a durable database.

I would use a relational database initially because commands have structured data, relationships, constraints, and state transitions that benefit from transactional consistency.

### Step 4: Publish the command

After the command is persisted, it needs to enter the scheduling pipeline.

One potential failure is:

1. The database successfully stores the command.
2. The application crashes before publishing the command to the message broker.

Now the command exists in the database but is never processed.

To avoid this, I would use the **transactional outbox pattern**.

Within one database transaction:

1. Insert the command record.
2. Insert an outbox event indicating that the command was created.
3. Commit the transaction.

A separate publisher reads the outbox and publishes the event to the message broker.

After successful publication, it marks the outbox record as published.

```text
             COMMAND SERVICE
                    |
                    v
              DB TRANSACTION
                    |
             +------+------+
             |             |
             v             v
        Command Table  Outbox Table
                           |
                           v
                    Outbox Publisher
                           |
                           v
                     Message Broker
```

This ensures that the command record and the intent to publish it are committed together.

The publisher may publish an event more than once if it crashes after publishing but before marking the event as complete. Consumers must therefore be idempotent.

### Step 5: Schedule the command

The Command Scheduler consumes command events and determines when they can be transmitted.

This is important because satellites do not necessarily have continuous connectivity.

The scheduler needs information such as:

- Satellite orbital or predicted visibility data.
- Ground station locations.
- Ground station availability.
- Scheduled communication windows.
- Command priority.
- Command expiration.
- Existing scheduled transmissions.

For each command, it determines the next valid communication opportunity.

Example:

```text
Command created:       14:00
Satellite reachable:   14:15 - 14:25
Command expiration:    15:00

Scheduled transmission: 14:15
```

The scheduler can maintain a persistent schedule of upcoming transmissions.

I would not rely exclusively on an in-memory timer because a scheduler restart could lose pending work.

A persistent database or scheduling service should be the source of truth.

### Step 6: Select a ground station

The scheduler selects an appropriate ground station.

Consider:

- Is the station operational?
- Can it see the satellite during the communication window?
- Is the station already reserved?
- Does it support the required communication protocol?
- Does it have sufficient capacity?

If several stations are available, the scheduler can select one based on availability, expected link quality, capacity, and operational policy.

Ground station scheduling may require coordination to avoid assigning conflicting transmissions to the same station.

### Step 7: Transmit the command

The Command Scheduler sends the command to the Ground Station Interface.

The Ground Station Interface communicates with the selected ground station.

The ground station then transmits the command over the communication link.

```text
Command Service
      |
      v
Command Database
      |
      v
Command Queue
      |
      v
Command Scheduler
      |
      v
Ground Station Interface
      |
      v
Ground Station
      |
      v
Satellite
```

At this point, it is important to distinguish between different meanings of delivery.

A successful API response does not mean the satellite received the command.

Likewise, successful transmission by the ground station does not necessarily mean the satellite executed the command.

### Step 8: Track command status

I would define an explicit command state machine.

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
TRANSMITTING
   |
   v
TRANSMITTED
   |
   v
ACKNOWLEDGED
   |
   v
EXECUTED
```

Failure and alternate states might include:

```text
REJECTED
EXPIRED
FAILED
CANCELLED
RETRY_PENDING
```

These states represent different milestones.

For example:

- `TRANSMITTED`: Ground station reports that transmission completed.
- `ACKNOWLEDGED`: Satellite confirms receipt.
- `EXECUTED`: Satellite reports that the command was successfully carried out.

The distinction is important because a command can be received but fail during execution.

The command record should be updated as acknowledgments and execution results arrive.

### Step 9: Make status available to operators

The operator should be able to query:

```http
GET /commands/cmd-123
```

Example response:

```json
{
  "command_id": "cmd-123",
  "satellite_id": "sat-42",
  "status": "ACKNOWLEDGED",
  "created_at": "2026-12-24T14:00:00Z",
  "transmitted_at": "2026-12-24T14:15:02Z",
  "acknowledged_at": "2026-12-24T14:15:05Z"
}
```

For a dashboard, I could also provide WebSocket or server-sent event updates so operators see status changes without repeatedly polling.

---

## 7. Handle Command Delivery Failures

This is a major area where the interviewer may push deeper.

**Interviewer:** What happens if the satellite is unreachable?

**My response:**

"I wouldn't discard the command. Since the command is durably stored, the scheduler can keep it pending until another valid communication window becomes available."

The scheduler would:

1. Detect that the satellite is unavailable.
2. Keep the command in a pending state.
3. Check the next communication opportunity.
4. Reschedule the command.
5. Expire it if its deadline passes.

### What if the ground station fails?

If a ground station becomes unavailable:

1. Mark the station as unhealthy.
2. Stop assigning new transmissions to it.
3. Identify other eligible ground stations.
4. Reschedule affected commands.
5. Preserve command state so that no command is lost.

### What if the ground station transmits but the acknowledgment is lost?

This is more difficult.

Suppose:

1. The ground station transmits a command.
2. The satellite receives and executes it.
3. The acknowledgment is lost.
4. The ground system assumes delivery failed.

If the system blindly retries, the satellite may execute the command twice.

This is a classic distributed-systems problem.

There is no general way to guarantee exactly-once execution across an unreliable network merely by retrying messages.

### Solution: Idempotency and duplicate detection

Every command should have a unique command ID.

The satellite or its onboard command-processing software should maintain a record of recently processed command IDs.

When it receives a command:

1. Check whether the command ID has already been processed.
2. If it has, return the previous result instead of executing it again.
3. If it has not, validate and execute it.
4. Record the result.
5. Return an acknowledgment.

Conceptually:

```text
Receive command
      |
      v
Check command ID
      |
      v
Already processed?
    /       \
  Yes        No
   |          |
   v          v
Return      Validate
previous       |
result         v
             Execute
               |
               v
          Store result
               |
               v
          Send ACK
```

This requires onboard support. If the satellite cannot deduplicate commands, the ground system must use command-specific safety policies and carefully handle ambiguous outcomes.

For example, setting a desired orientation to 15 degrees is more naturally idempotent than issuing an instruction to rotate another 15 degrees.

### Delivery guarantees

I would explain that the system should generally use at-least-once delivery between software components, with idempotent processing.

- At-most-once: A message is processed zero or one time, but may be lost.
- At-least-once: A message is retried until acknowledged, so duplicates are possible.
- Exactly-once: A much stronger end-to-end property that requires coordinated support from the consumer and the operation being performed.

For this system, I would prioritize durable delivery and duplicate-safe execution rather than claim that the network itself guarantees exactly-once delivery.

---

## 8. Design the Telemetry Workflow

Now I would move to the reverse direction.

"Commands are relatively low volume and need strong correctness guarantees. Telemetry is a higher-throughput ingestion pipeline, so I would design it somewhat differently."

### Step 1: Satellite transmits telemetry

The satellite sends telemetry over the communication link during an available communication window.

The ground station receives the signal and passes decoded data to ground-side software.

The physical layer and radio decoding are outside the scope of this software design, but the ground station interface is responsible for delivering the resulting data to our system.

### Step 2: Receive telemetry

The Ground Station Interface receives telemetry from the ground station.

Each message should contain or be associated with metadata such as:

```json
{
  "satellite_id": "sat-42",
  "message_id": "msg-789",
  "sequence_number": 10523,
  "timestamp": "2026-12-24T14:15:00Z",
  "payload_type": "POSITION",
  "payload": {
    "latitude": 35.1,
    "longitude": -120.2,
    "altitude": 550
  }
}
```

The system should authenticate the source and validate the message envelope before accepting it.

### Step 3: Publish to the message broker

The telemetry receiver publishes messages to a durable message broker.

I would use a broker such as Kafka when the system needs high-throughput ingestion, partitioned processing, and the ability to replay historical events.

```text
Ground Stations
       |
       v
Telemetry Ingestion
       |
       v
Message Broker
       |
       +-------------------+
       |                   |
       v                   v
Telemetry Processor   Historical Storage
       |
       v
Satellite State
       |
       v
Alerting / Monitoring
```

The broker buffers messages if downstream processing is temporarily unavailable.

This prevents a slow database or processing service from immediately overwhelming the ingestion layer.

### Step 4: Process telemetry

The Telemetry Processor consumes messages from the broker.

It performs several operations:

1. Validate the message structure.
2. Verify the satellite identity.
3. Decode the payload.
4. Validate data ranges and types.
5. Check timestamps and sequence numbers.
6. Detect duplicate messages.
7. Update the latest known satellite state.
8. Persist the telemetry record.
9. Publish relevant events.

For example, if a satellite reports an altitude outside an expected operating range, the processor could generate an anomaly event.

### Step 5: Store telemetry

I would separate current state from historical telemetry.

**Current satellite state:**

Stores the most recent known state for each satellite.

A relational or key-value database could work depending on access patterns.

Example:

```json
{
  "satellite_id": "sat-42",
  "last_seen": "2026-12-24T14:15:00Z",
  "position": {
    "latitude": 35.1,
    "longitude": -120.2,
    "altitude": 550
  },
  "battery_level": 92,
  "temperature": 24.5
}
```

**Historical telemetry:**

Stores time-series measurements and historical events.

A time-series database or partitioned analytical storage system would be appropriate.

Examples include:

- TimescaleDB
- InfluxDB
- Cloud object storage with an analytical query engine

I would choose based on query patterns, retention requirements, ingestion rate, and cost.

### Step 6: Make telemetry available

Operators and applications should be able to query:

- Latest satellite state
- Historical telemetry
- Satellite health
- Communication history
- Anomalies and alerts

Example:

```http
GET /satellites/sat-42/telemetry/latest
```

For historical data:

```http
GET /satellites/sat-42/telemetry?start=...&end=...
```

For dashboards that need live updates, the system can publish state-change events through WebSockets or another push mechanism.

---

## 9. Handle Telemetry Failures and Ordering

Telemetry introduces several additional distributed-systems challenges.

### What if telemetry arrives out of order?

Suppose the system receives:

```text
Sequence 100: Battery = 90%
Sequence 102: Battery = 88%
Sequence 101: Battery = 89%
```

If the system blindly updates the current state every time a message arrives, it could overwrite newer state with older data.

I would use sequence numbers and timestamps to determine message ordering.

The system should only update the latest state when the incoming measurement is newer according to the relevant ordering rules.

Historical records can still be retained even when they arrive out of order.

### What if telemetry is duplicated?

The telemetry processor should use message IDs or sequence numbers to detect duplicates.

The database should enforce uniqueness where appropriate, and consumers should be idempotent.

For example, a unique key might be:

```text
(satellite_id, message_id)
```

### What if the telemetry processor fails?

The broker retains unprocessed messages.

After the processor restarts, it can continue consuming from its last committed offset.

I would only commit offsets after processing has been successfully persisted, or use an equivalent mechanism that prevents acknowledging work before it is durable.

This means messages can be processed more than once after certain failures, so processing must be idempotent.

### What if the broker becomes unavailable?

The ground-side ingestion system needs a durable local buffer.

It can temporarily store received telemetry and forward it once the broker becomes available.

This is particularly important because ground station connectivity to the central system may also be intermittent.

If the local buffer fills, the system needs explicit capacity management, prioritization, and operational alerts.

It should never silently discard critical data.

---

## 10. Choose the Data Storage Strategy

I would explain that I don't need one database for everything.

Different types of information have different access patterns.

| Data | Storage choice | Reason |
|---|---|---|
| Commands | Relational database | Transactions, constraints, state transitions |
| Command history | Relational database or event store | Auditability and historical tracking |
| Latest satellite state | Key-value or relational database | Fast lookup by satellite ID |
| Historical telemetry | Time-series or analytical storage | High-volume time-based queries |
| Logs | Centralized log platform | Search and debugging |
| Metrics | Time-series database | Aggregations and monitoring |

### Why a relational database for commands?

Commands have clear relationships and state transitions.

For example, a command references a satellite and may have multiple transmission attempts and acknowledgment records.

A relational database gives us:

- ACID transactions
- Unique constraints
- Referential integrity
- Consistent updates
- Flexible queries

### Why not put everything in one database?

Telemetry volume can be much higher than command volume.

Combining everything into one database could cause ingestion workloads to interfere with command operations.

Separating storage allows independent scaling and retention policies.

---

## 11. Design for Scalability

Once the core functionality works, I would explain how the system scales.

### Horizontal scaling

Services should be stateless where possible so that multiple instances can run behind a load balancer.

For example:

```text
             Load Balancer
                   |
          +--------+--------+
          |        |        |
          v        v        v
        API 1    API 2    API 3
```

If traffic increases, additional instances can be added.

Persistent state belongs in databases or other shared infrastructure rather than in individual application instances.

### Partitioning the message broker

For telemetry, I would partition messages by satellite ID.

For example:

```text
Partition 0: sat-1, sat-4, sat-7
Partition 1: sat-2, sat-5, sat-8
Partition 2: sat-3, sat-6, sat-9
```

This can preserve ordering for messages belonging to a particular satellite within a partition while allowing parallel processing across partitions.

The actual partitioning strategy would depend on throughput and ordering requirements.

### Consumer groups

Multiple telemetry processors can operate as members of a consumer group.

Each partition is assigned to one consumer within that group.

This allows the processing workload to scale horizontally.

If the system needs separate consumers for alerting, analytics, and state updates, those can be independent consumer groups.

### Database scaling

Potential strategies:

- Index frequently queried fields.
- Partition historical telemetry by time or satellite.
- Use read replicas for read-heavy queries.
- Archive older telemetry to cheaper object storage.
- Use caching for frequently accessed satellite state.

I would avoid prematurely introducing sharding unless the workload demonstrates that a single database cannot handle the requirements.

---

## 12. Design for Reliability and Fault Tolerance

I would explain how the architecture behaves when individual components fail.

### Redundancy

Run multiple instances of critical services.

Use database replication and durable message storage.

Where feasible, support multiple ground stations for overlapping coverage.

### Timeouts

Every network operation should have a timeout.

Without timeouts, requests can hang indefinitely and consume resources.

### Retries

Retry transient failures with exponential backoff and jitter.

For example:

```text
Attempt 1: Immediately
Attempt 2: After 1 second
Attempt 3: After 2 seconds
Attempt 4: After 4 seconds
```

Jitter introduces randomness into retry timing so that many clients do not retry simultaneously.

Retries should have limits and respect command expiration deadlines.

### Circuit breakers

If a ground station interface repeatedly fails, the circuit breaker can temporarily stop sending requests to it.

This prevents continuous failures from overwhelming the service.

The circuit breaker can periodically allow a test request to determine whether the station has recovered.

### Dead-letter queues

Messages that repeatedly fail processing can be moved to a dead-letter queue.

This allows engineers to inspect and troubleshoot problematic messages without blocking the entire pipeline.

### Backpressure

If telemetry arrives faster than it can be processed, the system needs to control the rate of incoming work.

Possible approaches:

- Broker buffering
- Consumer scaling
- Bounded queues
- Rate limiting
- Prioritization
- Load shedding for noncritical workloads

The system should monitor queue depth and message age to detect growing backlogs.

---

## 13. Design Security

Satellite command systems have important security requirements because unauthorized commands could have serious consequences.

I would divide security into several layers.

### Authentication

Verify the identity of users and services.

Examples:

- OAuth 2.0 / OpenID Connect for operator-facing applications.
- Mutual TLS for service-to-service authentication.
- Device or station credentials for ground infrastructure.

### Authorization

Authentication answers who you are.

Authorization answers what you are allowed to do.

For example:

- An operator may be allowed to view telemetry.
- A mission controller may be allowed to issue certain commands.
- A privileged operator may be allowed to issue restricted commands.

Authorization should consider the user, satellite, command type, and operational context.

### Encryption

Use TLS for communication between ground-side services.

Protect sensitive data at rest.

The satellite communication link should use appropriate link-layer or application-layer cryptographic protection supported by the system.

### Replay protection

An attacker should not be able to capture an old valid command and replay it.

Possible protections include:

- Unique command IDs
- Sequence numbers
- Expiration timestamps
- Cryptographic authentication
- Nonces or counters

### Audit logging

Record:

- Who issued the command.
- Which satellite was targeted.
- What command was issued.
- When it was issued.
- Whether it was approved.
- Whether it was transmitted.
- Whether it was acknowledged and executed.

Audit logs should be protected against unauthorized modification.

---

## 14. Observability and Monitoring

I would make observability part of the initial architecture rather than an afterthought.

The system needs visibility into both software health and satellite communication health.

### Logging

Use structured logs with:

- Timestamp
- Service name
- Severity
- Satellite ID
- Command ID or message ID
- Correlation ID
- Error details

Centralize logs so engineers can investigate problems across services.

### Metrics

Useful metrics include:

| Metric | What it tells us |
|---|---|
| Commands created | Command system activity |
| Commands queued | Pending work |
| Command delivery latency | Time required to transmit commands |
| Command failure rate | Reliability of command delivery |
| Telemetry messages/sec | Ingestion throughput |
| Telemetry processing latency | Pipeline performance |
| Message queue depth | Backlog |
| Ground station availability | Communication infrastructure health |
| CPU and memory usage | Service resource consumption |
| Database latency | Persistence performance |

### Distributed tracing

Trace a command through:

```text
API Gateway
    |
    v
Command Service
    |
    v
Command Scheduler
    |
    v
Ground Station Interface
```

This helps determine where processing time is being spent.

Trace context should be propagated through asynchronous messages as well.

### Health monitoring

I would distinguish between:

- **Liveness:** Is the process running?
- **Readiness:** Is the service ready to receive work?
- **Dependency health:** Can it communicate with its database, broker, and other required dependencies?

For satellites, I would also track:

- Last successful communication
- Last received telemetry
- Last command acknowledgment
- Current or predicted communication window
- Battery and temperature readings
- Unexpected state changes

A satellite that is not currently reachable should not automatically be treated as unhealthy. It may simply be outside its expected communication window.

### Alerting

Alerts should be based on actionable conditions.

Examples:

- Command queue age exceeds an acceptable threshold.
- A command has not been acknowledged after its expected delivery window.
- Telemetry ingestion stops unexpectedly.
- Telemetry backlog continues growing.
- A ground station becomes unavailable.
- A satellite reports an abnormal operating condition.

---

## 15. SLIs, SLOs, and SLAs

I would explain that reliability should be measurable rather than described vaguely.

### SLI: Service Level Indicator

An SLI is a measurement of service performance.

Examples:

- Percentage of valid commands accepted successfully.
- Percentage of telemetry messages processed within a target time after reception.
- API request availability.
- Command acknowledgment rate within an expected communication window.

### SLO: Service Level Objective

An SLO is the target value for an SLI.

Example:

- 99.9% of command creation requests succeed.
- 99% of received telemetry messages are processed within 5 seconds.
- 99% of commands eligible for transmission are dispatched during their assigned communication window.

The exact targets must be based on actual system requirements.

### SLA: Service Level Agreement

An SLA is a formal agreement with customers or stakeholders that defines expected service levels and potentially consequences if they are not met.

For this system, I would be careful not to define command delivery availability as though the ground software controls satellite visibility.

We can measure application processing independently from the availability of the physical communication link.

---

## 16. Discuss Important Tradeoffs

An interviewer may ask why you chose particular technologies or patterns.

I would be ready to explain these decisions.

| Decision | Choice | Reason |
|---|---|---|
| Command storage | Relational database | Strong consistency and transactional updates |
| Command delivery | Durable queue | Commands must survive temporary failures |
| Command publishing | Transactional outbox | Avoid database/message broker dual-write problem |
| Command retries | At-least-once with idempotency | Durable delivery while protecting against duplicate execution |
| Telemetry ingestion | Message broker | Handles bursts and decouples processing |
| Telemetry storage | Time-series / analytical storage | Efficient time-based queries and high-volume data |
| Current satellite state | Key-value or relational storage | Fast lookup by satellite |
| Service communication | gRPC or HTTP | Efficient internal communication |
| Operator updates | WebSockets or server-sent events | Push status updates without constant polling |
| Monitoring | Metrics, logs, traces | Detect and diagnose problems |

### Monolith vs. microservices

I would not automatically make every component a separate microservice.

A modular monolith could be a reasonable starting point if the engineering team and system scale are small.

As the system grows, the command pipeline and telemetry pipeline may need to scale independently.

I would separate services based on independent scaling needs, operational ownership, and clear boundaries rather than simply maximizing the number of services.

### Strong consistency vs. eventual consistency

For command creation, authorization, and command state transitions, I would favor strong transactional guarantees.

For derived telemetry dashboards and analytics, eventual consistency may be acceptable.

For example, the historical telemetry pipeline may take a few seconds to update a dashboard without affecting the correctness of command execution.

---

## 17. Walk Through the Complete System

At this point, I would summarize the entire design to make sure the interviewer sees how the pieces fit together.

### Command path

```text
1. Operator creates command
          |
          v
2. API Gateway authenticates request
          |
          v
3. Command Service validates command
          |
          v
4. Command + outbox event persisted
          |
          v
5. Outbox publisher publishes event
          |
          v
6. Command Scheduler determines communication window
          |
          v
7. Scheduler selects ground station
          |
          v
8. Ground Station Interface transmits command
          |
          v
9. Satellite receives command
          |
          v
10. Satellite sends acknowledgment
          |
          v
11. System updates command status
          |
          v
12. Operator sees command result
```

### Telemetry path

```text
1. Satellite generates telemetry
          |
          v
2. Ground station receives telemetry
          |
          v
3. Ground Station Interface forwards data
          |
          v
4. Telemetry Ingestion validates message
          |
          v
5. Message published to broker
          |
          v
6. Telemetry Processor consumes message
          |
          v
7. Data decoded and validated
          |
          v
8. Latest satellite state updated
          |
          v
9. Historical telemetry persisted
          |
          v
10. Alerts and events generated
          |
          v
11. Operators query data or receive updates
```

### Final architecture diagram

```text
                     OPERATORS / APPLICATIONS
                                |
                                v
                           API GATEWAY
                                |
                +---------------+---------------+
                |                               |
                v                               v
         COMMAND SERVICE                 TELEMETRY API
                |                               ^
                v                               |
         COMMAND DATABASE                 SATELLITE STATE DB
                |                               ^
                v                               |
         TRANSACTIONAL OUTBOX               PROCESSOR
                |                               ^
                v                               |
         OUTBOX PUBLISHER                  MESSAGE BROKER
                |                               ^
                v                               |
          COMMAND QUEUE                          |
                |                               |
                v                               |
         COMMAND SCHEDULER                       |
                |                               |
                v                               |
       GROUND STATION INTERFACE -----------------+
                |
                v
          GROUND STATIONS
                |
                v
             SATELLITES


       HISTORICAL TELEMETRY STORAGE
                    ^
                    |
             TELEMETRY PROCESSOR


       OBSERVABILITY INFRASTRUCTURE
       Logs / Metrics / Traces / Alerts
                    ^
                    |
          All System Components
```

---

## 18. Likely Interviewer Follow-Up Questions

These are the questions I would prepare for after presenting the initial architecture.

### Question 1: What happens if a command is sent but the acknowledgment is lost?

**Answer:**

"The command's delivery state becomes ambiguous. I would retry using the same unique command ID and require duplicate detection on the satellite side. If the satellite has already processed the command, it should return the previous result rather than execute it again. Without onboard deduplication, we cannot safely assume a retry is harmless."

### Question 2: How do you prevent commands from being lost?

**Answer:**

"I would persist commands before attempting transmission, use a durable queue, and use a transactional outbox to avoid the database/message broker dual-write problem. Commands would remain pending until they reach a terminal state or expire."

### Question 3: How do you handle a satellite that is offline?

**Answer:**

"I would distinguish between a satellite being outside a communication window and a genuine failure. The scheduler would keep commands pending and dispatch them during the next valid window. Commands would have expiration times so stale commands aren't transmitted after they're no longer relevant."

### Question 4: Why use a message broker?

**Answer:**

"It decouples ingestion from processing, buffers bursts of telemetry, and allows multiple consumers to process events independently. It also gives us durable buffering when downstream services are unavailable."

### Question 5: Why use Kafka instead of a traditional message queue?

**Answer:**

"Kafka is a good fit for high-throughput telemetry because it provides partitioned logs, durable retention, consumer groups, and replay. A traditional queue such as RabbitMQ could be a better fit for some command-dispatch workflows. I'd choose based on ordering, throughput, retention, and delivery requirements rather than assuming one broker must handle everything."

### Question 6: How do you guarantee ordering?

**Answer:**

"I would partition telemetry by satellite ID so that messages for a given satellite are processed in order within a partition. I'd also use sequence numbers because messages can arrive out of order before reaching the broker. For commands, I'd enforce the required ordering in the scheduler and command state machine."

### Question 7: What if a telemetry processor crashes after processing a message but before committing its offset?

**Answer:**

"The broker may deliver that message again after recovery. I'd make processing idempotent using message IDs or sequence numbers and database uniqueness constraints. I'd only acknowledge or commit work after its durable effects have been recorded."

### Question 8: What if telemetry arrives faster than the system can process it?

**Answer:**

"The broker provides buffering, and I can scale consumers horizontally. I'd monitor queue depth and message age to detect a growing backlog. If necessary, I'd apply backpressure and prioritize critical telemetry rather than allowing memory usage to grow without bounds."

### Question 9: How would you handle a failed ground station?

**Answer:**

"I'd monitor station health, stop scheduling new transmissions to it, and reschedule pending commands to another eligible station if one is available. I'd also preserve command state so that a station failure doesn't result in lost commands."

### Question 10: How would you prevent unauthorized commands?

**Answer:**

"I'd authenticate users and services, enforce role- and resource-based authorization, validate command parameters, protect communication with cryptographic authentication, and maintain an immutable audit trail. I'd also use sequence numbers and expiration information to prevent replay."

### Question 11: How would you scale the system to thousands of satellites?

**Answer:**

"I'd horizontally scale stateless services, partition telemetry by satellite ID, add message consumers, partition historical storage, and use separate command and telemetry workloads. I'd also make ground station scheduling distributed so that multiple scheduler instances can coordinate without assigning conflicting resources."

### Question 12: What happens if the command scheduler crashes?

**Answer:**

"The database remains the source of truth for pending commands and scheduled transmissions. After recovery, the scheduler can resume from persisted state. I would also ensure that only one active scheduling operation can claim a given resource or command at a time, using database transactions or leases with fencing tokens where appropriate."

### Question 13: How do you know whether a satellite is healthy?

**Answer:**

"I'd combine communication status with telemetry-derived health. I'd track the last successful communication, expected communication windows, battery level, temperature, and other operational measurements. I wouldn't classify a satellite as unhealthy just because it isn't reachable outside its expected communication window."

### Question 14: What if two operators issue conflicting commands?

**Answer:**

"I'd use authorization, command validation, and explicit command ordering. For commands that modify the same operational state, I would define conflict rules and possibly require an approval or reservation mechanism. The command service should use transactional checks to prevent conflicting operations from being accepted simultaneously."

### Question 15: How would you recover after a complete ground-system outage?

**Answer:**

"I'd recover durable databases and broker state from replicated storage or backups, restore service dependencies, and resume pending work from persisted command state and message offsets. Ground stations should buffer data locally where possible. I'd also reconcile commands with satellite acknowledgments and telemetry because some transmissions may have completed before the outage but their results may not have reached the central system."

---

## 19. What I Would Prioritize During the Interview

I would not spend equal time on every component. The interviewer is likely more interested in how I reason through difficult engineering decisions than in how many technologies I can name.

My priorities would be:

1. Clarify the scope and requirements.
2. Separate command uplink from telemetry downlink.
3. Draw a simple high-level architecture.
4. Walk through command creation, scheduling, transmission, and acknowledgment.
5. Explain intermittent connectivity and reliable delivery.
6. Walk through telemetry ingestion, processing, and storage.
7. Explain how the system handles failures and scales.
8. Discuss security, observability, and tradeoffs.

If the interviewer wants more depth, I would expand the relevant component instead of continuing to introduce new services.

---

## 20. How to Structure Your Actual Answer

Here is the order I would follow in the interview.

| Stage | Approximate time | What to accomplish |
|---|---:|---|
| Clarification | 3–5 min | Establish scope and assumptions |
| Requirements | 3–5 min | Define functional and nonfunctional requirements |
| Scale estimation | 2–3 min | Estimate telemetry and command workloads |
| High-level architecture | 5–7 min | Draw the major components |
| Command workflow | 8–10 min | Explain durable command delivery and scheduling |
| Telemetry workflow | 5–7 min | Explain ingestion, processing, and storage |
| Failure handling | 5–8 min | Discuss retries, duplicate detection, and outages |
| Scaling and security | 3–5 min | Explain how the design evolves |
| Follow-up discussion | Remaining time | Go deeper into interviewer questions |

These are flexible guidelines, not a script you must finish within a fixed time. Let the interviewer direct the depth.

### The most important concepts to understand

If I were preparing for this interview, I would make sure I could explain these without memorizing the entire architecture:

1. **Asynchronous communication:** Why commands and telemetry should not depend on synchronous end-to-end requests.
2. **Message brokers:** How they decouple components and buffer workloads.
3. **Durable storage:** Why commands must be persisted before transmission.
4. **Transactional outbox:** How to avoid losing events between database writes and message publication.
5. **Idempotency:** How to safely handle duplicate commands and telemetry.
6. **Delivery guarantees:** Why exactly-once execution is difficult across unreliable networks.
7. **Scheduling:** How communication windows affect command delivery.
8. **Partitioning:** How to scale telemetry processing while preserving per-satellite ordering.
9. **Fault tolerance:** How the system recovers from service, station, and network failures.
10. **Security:** How to prevent unauthorized or replayed commands.

## Final Takeaway

The central engineering challenge is not simply sending data to a satellite. It is coordinating reliable communication across an unreliable, intermittent network.

The architecture should therefore:

- Persist commands before transmission.
- Schedule commands around communication availability.
- Track transmission, acknowledgment, and execution separately.
- Use unique IDs and idempotent processing to handle retries.
- Buffer telemetry and process it asynchronously.
- Preserve historical data and maintain the latest satellite state.
- Scale command and telemetry workloads independently.
- Provide security, monitoring, and recovery mechanisms throughout the system.

If I can explain those decisions clearly, defend the tradeoffs, and adapt the design when the interviewer introduces a failure scenario, I will have demonstrated much more than the ability to draw a system diagram.