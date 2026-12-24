# Distributed Systems

## 1. Introduction

A distributed system is a collection of independent computers or services that communicate over a network and work together to accomplish a task.

Instead of running an entire application on one machine, responsibilities are distributed across multiple machines.

Examples include:
- Cloud applications.
- Payment processing systems.
- Microservices architectures.
- Distributed databases.
- Satellite communication networks.
- Large-scale data processing systems.

### Why use distributed systems?

Distributed systems allow applications to:
- Scale horizontally.
- Handle large workloads.
- Improve availability.
- Separate responsibilities.
- Continue operating when individual components fail.
- Place processing closer to users or devices.

### The main challenge

Distributed systems introduce problems that are much less common in a single-machine application.

For example:
- Network communication can fail.
- Messages can be delayed or duplicated.
- Machines can crash independently.
- Different services can have inconsistent views of data.
- There is no perfectly reliable shared clock.

**The central idea:** A distributed system must coordinate independent components despite unreliable communication and partial failures.

---

## 2. Distributed Architecture

A distributed application commonly consists of multiple services, each responsible for a particular function.

For example, a satellite management system might contain:

- Command Service: Creates and manages commands.
- Telemetry Service: Receives and processes telemetry.
- Satellite Service: Maintains satellite information.
- Authentication Service: Handles identity and permissions.
- Database: Persists application state.
- Message Broker: Routes asynchronous messages.

### Example architecture

```text
                  Client Application
                          |
                     API Gateway
                          |
             +------------+------------+
             |            |            |
        Command       Telemetry     Satellite
        Service        Service       Service
             |            |            |
             +------------+------------+
                          |
                     Message Broker
                          |
                  Background Workers
                          |
                      Databases
```

Each service can run on a different machine or container.

### Service communication

Services generally communicate in two ways:

**Synchronous communication**

One service sends a request and waits for a response.

Examples:
- HTTP REST.
- gRPC unary RPC.

**Asynchronous communication**

One service sends a message without waiting for the receiving service to finish processing it.

Examples:
- Message queues.
- Event streams.
- Publish/subscribe systems.

### When to use each

Synchronous communication is useful when the caller needs an immediate answer.

Asynchronous communication is useful when:
- Processing takes time.
- The receiver may be temporarily unavailable.
- Work should be decoupled.
- The system needs buffering.
- Multiple consumers need the same event.

---

## 3. Partial Failures

One of the defining characteristics of distributed systems is that individual components can fail independently.

In a single-machine application, a process may crash and bring down the entire application.

In a distributed system, one service can fail while the rest continue running.

### Examples

- The command service is running, but the database is unavailable.
- The telemetry service is healthy, but the network connection to a ground station is down.
- A message broker accepts a message, but a consumer crashes before processing it.
- A service sends a request, but the response is lost.

### Why partial failures are difficult

Consider this sequence:

1. A command service sends a command to another service.
2. The receiving service processes the request.
3. The response gets lost.
4. The sender times out.

The sender does not know whether the operation succeeded.

There are two possibilities:
- The receiver never processed the request.
- The receiver processed the request, but the response was lost.

This is a fundamental distributed systems problem.

**Interview takeaway:** A timeout does not necessarily mean an operation failed. It means the caller did not receive a response within the expected time.

---

## 4. Timeouts and Retries

Network requests should not wait indefinitely.

A timeout defines how long a service waits for a response before treating the request as unsuccessful or uncertain.

### Why timeouts matter

Without timeouts:
- Threads can remain blocked indefinitely.
- Connections can be exhausted.
- Requests can accumulate.
- Failures can propagate throughout the system.

### Retries

A retry attempts an operation again after a failure.

For example:

```text
Client
  |
  | Request
  v
Service A
  |
  | Timeout
  v
Retry request
```

Retries are useful for temporary failures, but they can also make an outage worse.

Imagine a database is overloaded. Every service retries its failed requests immediately. The additional traffic increases the database load, causing even more failures.

### Exponential backoff

Exponential backoff increases the delay between retry attempts.

Example:

| Attempt | Delay |
|---|---:|
| 1 | 1 second |
| 2 | 2 seconds |
| 3 | 4 seconds |
| 4 | 8 seconds |
| 5 | 16 seconds |

A maximum delay should be configured to prevent excessively long waits.

### Jitter

Jitter adds randomness to retry delays.

Without jitter, thousands of clients may retry at exactly the same time.

This can create a thundering herd problem.

With jitter, retries become distributed over time.

### Retry considerations

Before retrying, consider:
- Is the failure temporary?
- Is the operation safe to repeat?
- Is there an overall deadline?
- How many retries are allowed?
- Could retrying increase system load?

**Interview takeaway:** Retries should be bounded, use backoff and jitter, and only be used when the operation is safe to retry.

---

## 5. Idempotency and Duplicate Requests

An operation is idempotent if performing it multiple times has the same effect as performing it once.

For example:

```text
Set satellite mode to SAFE
```

Sending this request multiple times should leave the satellite in the same state.

Compare that with:

```text
Increase satellite altitude by 100 meters
```

Executing this command twice has a different result than executing it once.

### Why idempotency matters

In distributed systems, a sender may not know whether a request succeeded.

It may retry after a timeout, resulting in duplicate requests.

### Idempotency keys

A client can assign a unique identifier to each logical operation.

Example:

```text
command_id: 12345
operation: SetMode
target: SAT-001
```

The receiving service records processed command IDs.

If it receives the same command ID again, it can return the previously recorded result rather than executing the operation again.

### Important distinction

An idempotency key alone does not guarantee exactly-once execution.

The receiving system must reliably coordinate:
- Recording the request ID.
- Performing the operation.
- Recording the result.

If these steps are not handled correctly, a crash between them can still cause duplicate effects.

**Interview takeaway:** Design operations to be idempotent whenever possible, especially when requests may be retried.

---

## 6. Delivery Guarantees

Distributed systems often need to decide what guarantees they provide when sending messages.

There are three commonly discussed delivery models.

### At-most-once delivery

A message is delivered zero or one times.

The system does not retry messages in a way that could produce duplicates.

Advantages:
- No duplicate delivery.

Disadvantages:
- Messages can be lost.

### At-least-once delivery

A message is delivered one or more times.

The system retries until delivery is acknowledged or a retry policy is exhausted.

Advantages:
- Better protection against message loss.

Disadvantages:
- Duplicate messages are possible.

Consumers must handle duplicates safely.

### Exactly-once processing

The desired outcome is that a logical operation affects the system only once.

This is difficult to guarantee across independent services and external systems.

A practical approach is:
- At-least-once message delivery.
- Stable message IDs.
- Idempotent consumers.
- Durable processing records.
- Transactional state updates where possible.

This provides effectively-once business behavior for many workflows without requiring a magical exactly-once network.

### Satellite example

A ground station sends a command to a satellite.

It does not receive an acknowledgment, so it retries.

The satellite receives the command twice.

If the command is not idempotent or deduplicated, it may execute twice.

The system needs a way to identify duplicate commands and track execution results.

---

## 7. Distributed Coordination

Sometimes multiple services or machines need to coordinate access to shared resources.

For example, two ground stations may both attempt to send commands to the same satellite.

Without coordination, they could send conflicting commands.

### Distributed locks

A distributed lock allows only one participant to access a resource or perform a protected operation at a time.

Example:

```text
Ground Station A ----\
                      >---- Distributed Lock ---- Satellite SAT-001
Ground Station B ----/
```

Only one station should hold the lock for the relevant operation.

### Lock expiration

Distributed locks commonly use leases or expiration times.

If a process crashes while holding a lock, the lock eventually expires.

However, expiration introduces a subtle problem:

1. Process A acquires a lock.
2. Process A pauses for a long time.
3. Its lock expires.
4. Process B acquires the lock.
5. Process A resumes and continues operating.

Now both processes may believe they can access the resource.

### Fencing tokens

A fencing token is a monotonically increasing number assigned when a lock is acquired.

The protected resource rejects operations with an older token.

Example:

```text
Process A receives token 10
Process B receives token 11
```

If Process A resumes and attempts a write with token 10, the resource rejects it because token 11 is newer.

This prevents an expired lock holder from performing stale operations, assuming the resource enforces fencing.

### When coordination is needed

- Exclusive command execution.
- Leader election.
- Shared resource management.
- Scheduled jobs.
- Configuration changes.

**Interview takeaway:** Distributed locks are not automatically safe simply because they have expiration times. Consider process pauses, network partitions, and fencing.

---

## 8. Leader Election

Leader election is the process of selecting one node to coordinate a group of distributed nodes.

The leader may be responsible for:
- Scheduling work.
- Managing shared resources.
- Coordinating writes.
- Maintaining cluster membership.
- Assigning tasks to workers.

### Example

Suppose three ground stations can coordinate a satellite network.

One station is elected leader.

```text
              Leader
             /      \
        Follower   Follower
```

If the leader fails, the remaining nodes elect a new leader.

### Why leader election matters

Without a clear leader, multiple nodes might independently attempt the same coordination tasks.

This can create conflicting decisions.

### Challenges

- Detecting whether a leader has failed.
- Handling network partitions.
- Preventing multiple active leaders.
- Ensuring followers agree on the new leader.
- Recovering when an old leader reconnects.

### Common algorithms

**Raft**

A consensus algorithm designed to make distributed coordination easier to understand.

It provides leader election, log replication, and a way for nodes to agree on committed operations.

**Paxos**

A family of consensus algorithms that allows distributed nodes to agree on values despite failures, under its assumptions.

You generally do not need to implement these algorithms in an interview unless explicitly asked. Understand the problem they solve and their high-level behavior.

---

## 9. Consensus

Consensus is the process by which distributed nodes agree on a value or sequence of operations.

For example, multiple replicas may need to agree on:
- Which command was committed.
- Which node is the leader.
- The order of configuration updates.
- The current state of a replicated log.

### Why consensus is difficult

Nodes communicate over unreliable networks.

Messages can be:
- Delayed.
- Lost.
- Duplicated.
- Delivered out of order.

Nodes can also crash and restart.

Consensus algorithms help nodes reach agreement despite these failures.

### Raft overview

Raft uses three main roles:

- **Leader:** Handles client requests and coordinates log replication.
- **Follower:** Receives log entries from the leader.
- **Candidate:** Requests votes during an election.

A simplified process:

1. Followers expect periodic messages from the leader.
2. If a follower stops hearing from the leader, it may become a candidate.
3. The candidate requests votes.
4. If it receives a majority, it becomes leader.
5. The leader replicates log entries to followers.
6. An entry is committed when the required majority has acknowledged it.

### Majority quorum

A quorum is a minimum number of nodes required to make a decision.

For a cluster of five nodes, a majority is three.

If three nodes agree, the system can make progress even if two are unavailable.

### Important limitation

Consensus does not mean every node is always available.

A cluster that cannot reach a majority may stop accepting operations that require consensus.

This is an intentional tradeoff to preserve correctness.

---

## 10. Ordering and Eventual Consistency

Distributed systems often need to process events in a meaningful order.

Consider:

```text
1. Satellite enters SAFE mode.
2. Satellite resumes NORMAL mode.
```

If the second event is processed before the first, the final state may be incorrect.

### Message ordering

Messages can arrive out of order because of:
- Network delays.
- Multiple producers.
- Parallel processing.
- Retries.
- Multiple message brokers or partitions.

### Sequence numbers

A producer can attach an increasing sequence number to each event.

Example:

```text
Event 101: Satellite enters SAFE mode
Event 102: Satellite resumes NORMAL mode
```

A consumer can detect missing or out-of-order events.

### Timestamps

Timestamps can help determine when events occurred, but they are not always reliable for ordering.

Different machines may have clocks that are slightly different.

### Eventual consistency

Eventual consistency means replicas may temporarily disagree but should converge when updates stop and communication succeeds.

Example:

Two services maintain copies of a satellite's status.

One receives an update first. The other receives it later.

For a period, their views differ.

The system eventually synchronizes them.

### Conflict resolution

Possible strategies include:
- Last-write-wins.
- Version numbers.
- Sequence numbers.
- Application-specific merge logic.
- Rejecting conflicting updates.

Last-write-wins is simple, but it can discard valid updates if clocks are inaccurate or updates arrive out of order.

---

## 11. Time and Clock Synchronization

Time is surprisingly difficult in distributed systems.

Each machine has its own clock, and clocks can drift.

### Clock drift

Two machines may disagree about the current time.

For example:

```text
Machine A: 12:00:05
Machine B: 12:00:02
```

Even if Machine B generated an event first, Machine A's timestamp might appear earlier or later than expected.

### NTP

Network Time Protocol synchronizes computer clocks over a network.

It reduces clock differences but does not guarantee perfectly synchronized clocks.

### Logical clocks

Logical clocks help represent causal ordering without relying entirely on physical time.

Lamport timestamps are one example.

A Lamport clock:
- Increments when a process performs an event.
- Is updated when receiving a message.
- Helps establish a partial ordering of events.

### Vector clocks

Vector clocks track logical time across multiple processes.

They can help determine whether two events are causally related or concurrent.

### When this matters

- Ordering commands.
- Synchronizing telemetry.
- Resolving conflicting updates.
- Auditing distributed operations.
- Coordinating replicated state.

**Interview takeaway:** Do not rely on wall-clock timestamps alone to guarantee event ordering.

---

## 12. Distributed Transactions

A transaction that spans multiple independent services is more complicated than a transaction inside one database.

Suppose a command submission requires:
1. Creating a command record.
2. Reserving a satellite communication window.
3. Scheduling transmission.
4. Recording an audit event.

These operations may involve different services and databases.

A normal SQL transaction cannot automatically make all four operations atomic.

### Two-phase commit (2PC)

Two-phase commit is a protocol for coordinating a transaction across multiple participants.

It has two phases.

**Phase 1: Prepare**

The coordinator asks each participant whether it can commit.

Each participant prepares its changes and responds.

**Phase 2: Commit or abort**

If all participants are prepared, the coordinator tells them to commit.

If a participant cannot prepare, the coordinator tells them to abort.

### Advantages

- Can provide atomic commit across participants.
- Useful when all participants support the protocol.

### Disadvantages

- Coordination overhead.
- Participants may hold resources while waiting.
- Coordinator failure can leave participants blocked.
- Less suitable for loosely coupled services.

### When to use

Use distributed transactions when atomicity across multiple participants is essential and the system can tolerate the operational tradeoffs.

For many microservice architectures, a Saga is a more practical alternative.

---

## 13. Saga Pattern

A Saga manages a long-running transaction as a sequence of local transactions.

Each service commits its own local operation.

If a later step fails, the system executes compensating actions to undo or counteract previous steps.

### Example: Scheduling a satellite command

1. Command Service creates a command.
2. Scheduling Service reserves a communication window.
3. Transmission Service schedules transmission.
4. Notification Service reports success.

If transmission scheduling fails, the system may:
- Cancel the communication window reservation.
- Mark the command as failed or pending rescheduling.
- Notify the user.

These are compensating actions.

### Saga orchestration

A central coordinator controls the sequence of operations.

```text
          Saga Coordinator
                 |
       +---------+---------+
       |         |         |
    Create    Reserve   Schedule
    Command   Window    Transmission
```

### Saga choreography

Services communicate through events rather than relying on one central coordinator.

Example:

```text
CommandCreated
      |
      v
WindowReserved
      |
      v
TransmissionScheduled
      |
      v
CommandReady
```

### Orchestration vs. choreography

| Orchestration | Choreography |
|---|---|
| Central coordinator | Services react to events |
| Easier to visualize workflow | More decentralized |
| Explicit control flow | Control flow emerges from event interactions |
| Coordinator can become complex | Harder to trace long workflows |

### Important limitation

A compensating action is not always a true rollback.

If a command has already been transmitted to a satellite, the system cannot simply undo the transmission. It may need to issue a separate corrective command.

**Interview takeaway:** Sagas provide a way to manage multi-service workflows without requiring one global database transaction.

---

## 14. Fault Tolerance and Resilience Patterns

Distributed systems should be designed to handle component failures without taking down the entire application.

### Circuit breaker

A circuit breaker prevents repeated requests to a failing service.

It has three states:

**Closed**
- Requests flow normally.
- Failures are monitored.

**Open**
- Requests are blocked temporarily.
- The failing service gets time to recover.

**Half-open**
- A limited number of test requests are allowed.
- If successful, the circuit closes.
- If unsuccessful, it opens again.

Example:

```text
Client
  |
Circuit Breaker
  |
Unhealthy Service
```

### Bulkheads

Bulkheads isolate resources so one failure does not consume all application capacity.

For example, separate thread pools can be used for:
- Telemetry processing.
- Command submission.
- User requests.

If telemetry processing becomes overloaded, it should not exhaust the resources needed to submit commands.

### Rate limiting

Rate limiting restricts how many requests a client can make over a period of time.

It protects services from overload.

Common algorithms:
- Fixed window.
- Sliding window.
- Token bucket.
- Leaky bucket.

### Load balancing

A load balancer distributes requests across multiple service instances.

Common strategies:
- Round robin.
- Least connections.
- Weighted distribution.
- Consistent hashing.

Health checks help prevent traffic from being routed to unhealthy instances.

---

## 15. Observability in Distributed Systems

When an application runs across multiple services, debugging becomes more difficult.

A request may travel through several services before completing.

Observability helps determine what happened.

### Logs

Logs record discrete events.

Example:

```text
Command 12345 created
Command 12345 queued
Command 12345 transmitted
Command 12345 acknowledged
```

Logs should include identifiers that make it possible to correlate activity.

### Metrics

Metrics measure system behavior over time.

Examples:
- Request rate.
- Error rate.
- CPU usage.
- Queue depth.
- Database latency.
- Message processing time.
- Satellite communication success rate.

### Distributed tracing

Tracing follows a request as it travels through multiple services.

A trace contains spans representing individual operations.

Example:

```text
Client Request
      |
      v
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
Transmission Service
```

A trace ID connects these operations.

### Why all three matter

| Tool | Answers |
|---|---|
| Logs | What happened? |
| Metrics | How is the system behaving? |
| Traces | Where did the request spend time or fail? |

---

## 16. Designing a Distributed Satellite Communication System

This section brings the concepts together.

Imagine building a system that allows users to submit commands to satellites and receive telemetry.

### Requirements

Functional:
- Submit commands.
- Receive telemetry.
- Track command execution.
- View satellite status.
- Support multiple satellites and ground stations.

Non-functional:
- Reliable command delivery.
- Durable storage.
- High availability.
- Scalability.
- Secure communication.
- Tolerance for intermittent connectivity.

### Possible architecture

```text
                  User Application
                         |
                    API Gateway
                         |
                 Command Service
                         |
                    PostgreSQL
                         |
                    Message Queue
                         |
                 Transmission Workers
                         |
                  Ground Stations
                         |
                     Satellites
                         |
                  Telemetry Receiver
                         |
                    Message Queue
                         |
                 Telemetry Workers
                         |
                  Time-Series DB
```

### Command workflow

1. User submits a command.
2. API validates authentication and permissions.
3. Command Service validates the request.
4. Command is persisted with a unique command ID.
5. A message is published for transmission.
6. A transmission worker receives the message.
7. The ground station sends the command.
8. The satellite executes the command.
9. The satellite sends an acknowledgment.
10. The system updates command status.

### Failure scenarios

**Scenario 1: Database unavailable**

The command should not be acknowledged as successfully accepted if it was not durably persisted.

The API can return an error or an appropriate retryable response.

**Scenario 2: Message broker unavailable**

The command may already be persisted, but it cannot yet be published.

A reliable publishing mechanism is needed so the command is not lost.

One solution is the transactional outbox pattern.

**Scenario 3: Ground station loses connectivity**

The transmission worker should retain or requeue work according to the command's expiration and retry policy.

It should not discard commands simply because the satellite is temporarily unreachable.

**Scenario 4: Acknowledgment is lost**

The system may retry transmission.

The satellite or receiving gateway should recognize duplicate command IDs and prevent duplicate execution.

**Scenario 5: Two ground stations try to control the same satellite**

The system may need coordination, such as a lease or ownership mechanism, with fencing or another way to prevent stale controllers from acting.

**Scenario 6: Telemetry arrives out of order**

Use sequence numbers, timestamps, and versioning to detect and handle out-of-order data.

### The transactional outbox pattern

The outbox pattern solves a common problem:

A service updates its database but fails to publish the corresponding event.

Without protection:
- The database says a command exists.
- The message broker never receives the command event.

With the outbox pattern:

1. The service writes the command and an outbox record in the same database transaction.
2. A separate publisher reads pending outbox records.
3. The publisher sends them to the message broker.
4. The publisher marks them as delivered.
5. If publishing fails, it retries.

The message may be published more than once, so consumers should be idempotent.

---

## 17. Common Distributed Systems Interview Questions

### Fundamentals

1. What is a distributed system?
2. What problems do distributed systems solve?
3. What is a partial failure?
4. Why are distributed systems harder to debug than monolithic applications?
5. What is the difference between synchronous and asynchronous communication?
6. What is horizontal scaling?
7. What is a single point of failure?

### Reliability and delivery

8. Why are timeouts important?
9. How does exponential backoff work?
10. What is jitter?
11. What is a thundering herd?
12. What does idempotent mean?
13. How do you prevent duplicate requests?
14. What is the difference between at-most-once and at-least-once delivery?
15. Why is exactly-once processing difficult?
16. What happens when a service times out waiting for another service?

### Coordination and consensus

17. What is a distributed lock?
18. What happens if a process holding a lock pauses?
19. What is a fencing token?
20. What is leader election?
21. What is consensus?
22. What is a quorum?
23. How does Raft work at a high level?
24. What happens if a cluster loses its majority?

### Consistency and transactions

25. What is eventual consistency?
26. What is strong consistency?
27. Why can messages arrive out of order?
28. What are logical clocks?
29. What is two-phase commit?
30. What is a Saga?
31. What is the difference between Saga orchestration and choreography?
32. What is a compensating transaction?
33. What is the transactional outbox pattern?

### Resilience and observability

34. What is a circuit breaker?
35. What is a bulkhead?
36. What is rate limiting?
37. What is load balancing?
38. What is distributed tracing?
39. How do logs, metrics, and traces differ?
40. How would you debug a request that fails somewhere across five services?

### Practical scenarios

41. How would you prevent duplicate satellite commands?
42. How would you handle a satellite that is offline?
43. How would you handle two ground stations attempting to control the same satellite?
44. How would you recover from a message broker outage?
45. How would you ensure a database update and message publication do not get out of sync?
46. How would you process telemetry that arrives out of order?
47. How would you prevent one overloaded service from affecting the entire system?
48. How would you design a service that must remain available during network interruptions?

---

## 18. Practical Interview Exercises

### Exercise 1: Handle a lost response

A service sends a request to another service. The receiver processes it, but the response is lost.

Explain:
- Why the sender cannot know whether the operation succeeded.
- Why retrying may cause duplicate effects.
- How idempotency keys help.
- How the receiver should persist processing state.

### Exercise 2: Design reliable command delivery

A ground station loses connectivity after receiving a command but before sending it to a satellite.

Explain:
- Where the command should be stored.
- How it is retried.
- How expiration should work.
- How duplicate transmission is handled.
- How command status is tracked.

### Exercise 3: Handle competing ground stations

Two ground stations attempt to send commands to the same satellite.

Explain:
- How ownership is established.
- Whether a distributed lock is appropriate.
- What happens if the owner crashes.
- How fencing tokens could help.
- How conflicting commands are handled.

### Exercise 4: Design a resilient service

A telemetry service depends on a database and message broker.

The database becomes slow, and the queue begins accumulating messages.

Explain:
- How timeouts help.
- How circuit breakers help.
- How bulkheads isolate workloads.
- How backpressure can prevent overload.
- How you would monitor the situation.

### Exercise 5: Handle multi-service workflows

A command workflow requires a command record, a communication window reservation, and transmission scheduling.

Explain:
- Why a normal database transaction is insufficient.
- How two-phase commit could work.
- How a Saga could work.
- What compensating actions would be required.
- What happens if the command has already been transmitted.

---

## 19. Knowledge Checklist

- [ ] What defines a distributed system?
- [ ] Partial failures
- [ ] Synchronous vs. asynchronous communication
- [ ] Timeouts and retries
- [ ] Exponential backoff and jitter
- [ ] Idempotency
- [ ] At-most-once, at-least-once, and effectively-once processing
- [ ] Distributed locks
- [ ] Fencing tokens
- [ ] Leader election
- [ ] Consensus and quorum
- [ ] Raft at a high level
- [ ] Event ordering
- [ ] Eventual consistency
- [ ] Clock drift and synchronization
- [ ] Logical clocks
- [ ] Two-phase commit
- [ ] Saga pattern
- [ ] Transactional outbox
- [ ] Circuit breakers
- [ ] Bulkheads
- [ ] Rate limiting
- [ ] Load balancing
- [ ] Logs, metrics, and distributed tracing

---

## 20. Final Takeaway

The most important distributed systems concepts are:

1. **Partial failures:** A component can fail while the rest of the system continues running.
2. **Retries and timeouts:** Communication failures require bounded retries and clear deadlines.
3. **Idempotency:** Duplicate requests must not create duplicate effects.
4. **Consistency:** Different services may temporarily disagree about system state.
5. **Coordination:** Distributed locks, leader election, and consensus help services coordinate.
6. **Distributed transactions:** Sagas and the outbox pattern help coordinate work across services.
7. **Fault tolerance:** Circuit breakers, bulkheads, and load balancing limit the impact of failures.
8. **Observability:** Logs, metrics, and traces make distributed behavior understandable.

For a satellite communication system, focus especially on **partial failures, intermittent connectivity, reliable command delivery, duplicate prevention, message ordering, and coordination between ground stations**.

The key interview skill is explaining what happens when something fails, how the system detects it, and how it recovers without losing or incorrectly executing work.