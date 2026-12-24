# Messaging & Event-Driven Architecture

## 1. Introduction

Messaging allows independent services to communicate by exchanging messages rather than directly depending on one another.

In a distributed system, services often need to notify other services that something happened or request that another component perform work.

For example, when a command is submitted to a satellite:

1. The Command Service creates the command.
2. It publishes a message indicating that the command is ready.
3. A Transmission Service receives the message.
4. The Transmission Service schedules the command for delivery.
5. Other services may receive events to update dashboards or audit logs.

Instead of the Command Service directly calling every other service, messaging allows components to communicate through an intermediary.

### Why use messaging?

- Decouples services.
- Supports asynchronous processing.
- Buffers work during temporary outages.
- Allows multiple consumers to process events.
- Improves scalability.
- Supports background processing.
- Helps systems tolerate intermittent connectivity.

**Core idea:** Messaging separates the production of work from the processing of work.

---

## 2. Message Queues

A message queue stores messages until a consumer processes them.

The producer sends a message to the queue. A consumer retrieves and processes it.

<AsyncImage query="message queue producer consumer architecture diagram simple labeled producer queue consumer" aspectRatio="16:9" width="100%" />

### Basic workflow

1. Producer creates a message.
2. Message is placed in a queue.
3. Consumer retrieves the message.
4. Consumer processes it.
5. Consumer acknowledges successful processing.
6. The queue removes or marks the message as completed.

### Example

A user submits a command to a satellite.

```text
Command Service
      |
      | Publish command
      v
  Command Queue
      |
      | Consume command
      v
Transmission Service
      |
      v
 Ground Station
```

The Command Service does not need to wait for the Transmission Service to finish.

It can persist the command and return an accepted response while transmission happens asynchronously.

### Benefits

**Decoupling**

The producer does not need to know which service processes the message.

**Buffering**

If consumers are temporarily unavailable, messages can wait in the queue.

**Load leveling**

A queue can absorb sudden traffic spikes while consumers process messages at a manageable rate.

**Independent scaling**

You can add more consumers when processing demand increases.

### Challenges

- Messages may be delivered more than once.
- Processing may fail.
- Queues can grow faster than consumers process them.
- Message ordering may not be guaranteed.
- Monitoring and operational complexity increase.

---

## 3. Point-to-Point Messaging

Point-to-point messaging uses a queue where messages are generally processed by one competing consumer.

Multiple consumers can listen to the same queue, but each message is assigned to one consumer for processing.

```text
             Producer
                |
                v
              Queue
             /     \
       Consumer A  Consumer B
```

Suppose three transmission workers consume from the same command queue.

Each command is assigned to one worker, allowing work to be distributed across workers.

### When to use it

- Background jobs.
- Command transmission.
- Image processing.
- Report generation.
- Task distribution.

### Important distinction

Point-to-point messaging is about distributing work among consumers.

It is different from publish/subscribe, where multiple independent subscribers can receive the same event.

---

## 4. Publish/Subscribe (Pub/Sub)

Publish/subscribe allows a producer to publish an event without knowing who will receive it.

Subscribers express interest in particular event types or topics.

A messaging system distributes the event to those subscribers.

<AsyncImage query="publish subscribe pub sub messaging architecture diagram topic multiple subscribers" aspectRatio="16:9" width="100%" />

### Example

A satellite reports that it has entered SAFE mode.

The Telemetry Service publishes:

```json
{
  "event_type": "SatelliteModeChanged",
  "satellite_id": "SAT-001",
  "mode": "SAFE"
}
```

Multiple services subscribe to this event:

- Dashboard Service updates the displayed status.
- Alert Service notifies operators.
- Analytics Service records the event.
- Audit Service stores the change.

The Telemetry Service does not need to know about any of these consumers.

### Advantages

- Loose coupling.
- Multiple independent consumers.
- New subscribers can be added without changing the producer.
- Supports event-driven architectures.

### Disadvantages

- Harder to trace the complete workflow.
- Consumers may process events at different times.
- Duplicate delivery is possible.
- Event schemas must be managed carefully.

---

## 5. Queues vs. Topics

These terms are often used when discussing messaging systems.

| Feature | Queue | Topic |
|---|---|---|
| Main model | Point-to-point | Publish/subscribe |
| Typical delivery | One competing consumer | Multiple subscribers |
| Primary purpose | Distribute work | Broadcast events |
| Example | Process a command | Notify services of a status change |

Actual behavior depends on the messaging technology. Some platforms support both queues and topics, while others use a unified stream or log model.

---

## 6. Message Brokers

A message broker is infrastructure that receives, stores, routes, and delivers messages between services.

It acts as an intermediary between producers and consumers.

Common responsibilities:
- Accept messages.
- Route messages to queues or topics.
- Track delivery.
- Manage acknowledgments.
- Retry failed deliveries.
- Persist messages.
- Support consumer subscriptions.

### Common technologies

**<Entity value="RabbitMQ" category="software" disambig="Message broker"/>**

- Traditional message broker.
- Supports queues, exchanges, routing keys, and acknowledgments.
- Useful for task queues and flexible message routing.

**<Entity value="Apache Kafka" category="software" disambig="Distributed event streaming platform"/>**

- Distributed event streaming platform.
- Stores events in ordered partitions.
- Consumers track their position in the event stream.
- Useful for high-throughput event pipelines and replayable event histories.

**<Entity value="Amazon SQS" category="software" disambig="Cloud message queue service"/>**

- Managed message queue service.
- Supports standard and FIFO queue options.
- Useful for decoupling cloud services.

**<Entity value="NATS" category="software" disambig="Messaging and event streaming system"/>**

- Lightweight messaging system.
- Supports request/reply and publish/subscribe.
- JetStream adds persistence and streaming capabilities.

### How to choose

Choose based on:
- Throughput requirements.
- Ordering requirements.
- Persistence and replay requirements.
- Delivery guarantees.
- Routing complexity.
- Operational requirements.
- Cloud or deployment environment.

---

## 7. Kafka Fundamentals

Kafka is especially important because it is commonly used in large-scale distributed systems.

Unlike a traditional queue, Kafka stores messages in a durable, append-only log.

Consumers read from the log and track their own positions.

<AsyncImage query="Apache Kafka architecture diagram producer broker topic partitions consumer groups offsets" aspectRatio="16:9" width="100%"/>

### Topics

A topic is a named stream of events.

Examples:

```text
satellite.telemetry
satellite.commands
satellite.status
command.acknowledgments
```

Producers publish messages to topics, and consumers subscribe to them.

### Partitions

A topic is divided into partitions.

Each partition is an ordered sequence of messages.

Example:

```text
Topic: satellite.telemetry

Partition 0: Event 1 -> Event 2 -> Event 3
Partition 1: Event 4 -> Event 5 -> Event 6
Partition 2: Event 7 -> Event 8 -> Event 9
```

Partitions allow Kafka to distribute storage and processing across brokers.

### Ordering guarantees

Kafka guarantees ordering within a partition, not across an entire topic.

If events for the same satellite must be processed in order, use the satellite ID as the message key.

This causes messages with the same key to be routed to the same partition under the same partitioning configuration.

### Consumer groups

A consumer group allows multiple consumers to share the work of processing a topic.

Within a consumer group, a partition is assigned to only one consumer at a time.

Example:

```text
Topic: satellite.telemetry
       |
   +---+---+
   |   |   |
  P0  P1  P2
   |   |   |
   v   v   v
  C1  C2  C3

Consumer Group: telemetry-processors
```

If there are more consumers than partitions, some consumers will be idle.

If a consumer fails, its partitions can be reassigned to other consumers.

### Offsets

An offset identifies a message's position within a partition.

Consumers track offsets to remember how far they have processed.

For example:

```text
Partition 0:
Offset 0
Offset 1
Offset 2
Offset 3
Offset 4
```

A consumer that has committed offset 3 can resume from the appropriate next record according to the consumer's offset and processing configuration.

### Why Kafka is useful

- High-throughput event processing.
- Durable event storage.
- Multiple independent consumer groups.
- Event replay.
- Horizontal scalability.
- Stream processing.

---

## 8. Message Delivery Guarantees

Messaging systems provide different delivery guarantees.

### At-most-once

A message is delivered zero or one times.

The system avoids duplicates but may lose messages.

### At-least-once

A message is delivered one or more times.

The broker retries delivery until acknowledgment or until a configured failure policy is reached.

Duplicates are possible.

Consumers must be idempotent.

### Exactly-once

The system aims to ensure a logical message-processing result is applied only once.

This is difficult when processing involves multiple independent systems.

Kafka supports exactly-once semantics for certain Kafka-to-Kafka processing workflows using transactions and idempotent producers.

However, that does not automatically guarantee exactly-once effects in an external database or on a satellite.

### Practical approach

For many distributed applications:

1. Use durable messages.
2. Use at-least-once delivery.
3. Assign unique message IDs.
4. Make consumers idempotent.
5. Persist processing state.
6. Use transactions where appropriate.

This creates reliable behavior even when duplicate delivery occurs.

---

## 9. Acknowledgments and Message Processing

An acknowledgment tells the broker that a consumer has successfully processed a message.

### Basic workflow

```text
Broker
  |
  | Deliver message
  v
Consumer
  |
  | Process message
  |
  | Successful?
  v
 Acknowledge
```

If the consumer crashes before acknowledging, the broker may deliver the message again.

This is why consumers should be designed to handle duplicates.

### Acknowledgment timing

Consider two approaches.

**Acknowledge before processing**

The consumer acknowledges the message immediately and then starts processing.

Problem: If the consumer crashes during processing, the message may be lost from the queue.

**Acknowledge after processing**

The consumer acknowledges only after completing the work.

This reduces the chance of losing work, but duplicates may occur if processing succeeds and the consumer crashes before acknowledging.

For important operations, acknowledging after durable processing is generally safer.

---

## 10. Retries and Dead-Letter Queues

Not every message can be processed successfully on the first attempt.

Failures may be temporary:
- Database unavailable.
- Network timeout.
- External service unavailable.

A retry mechanism attempts processing again.

### Retry strategies

- Immediate retry.
- Fixed-delay retry.
- Exponential backoff.
- Exponential backoff with jitter.
- Delayed retry queue.

Retries should be bounded.

A message that will never succeed should not be retried forever.

### Dead-letter queue (DLQ)

A dead-letter queue stores messages that cannot be processed successfully after the configured retry policy.

Example:

```text
Main Queue
    |
    v
Consumer
    |
    | Failure
    v
 Retry Queue
    |
    | Retry limit exceeded
    v
Dead-Letter Queue
```

Operators can inspect dead-letter messages, identify the problem, and decide whether to correct and replay them.

### Important consideration

A DLQ prevents poison messages from repeatedly blocking normal processing.

A poison message is a message that consistently causes processing failures.

Examples:
- Invalid payload.
- Unsupported schema version.
- Missing required field.
- Application bug triggered by a specific record.

---

## 11. Message Ordering

Some applications require messages to be processed in order.

For example:

```text
1. Set satellite mode to SAFE.
2. Set satellite mode to NORMAL.
```

If the second event is processed first, the resulting state may be incorrect.

### Why ordering breaks

- Multiple consumers process messages concurrently.
- Network delays.
- Retries.
- Multiple producers.
- Parallel message partitions.

### Strategies

**Partition by key**

In Kafka, use the satellite ID as the message key so events for one satellite go to the same partition.

**Single consumer**

Use one consumer for a queue or partition when strict sequential processing is required.

**Sequence numbers**

Attach an increasing sequence number to each event.

Consumers can detect missing or out-of-order messages.

**Version checks**

Reject or ignore updates older than the current version.

### Tradeoff

Strict ordering can reduce parallelism.

A system should preserve ordering only where necessary.

For example, telemetry from different satellites may be processed in parallel, while commands for the same satellite may require ordering.

---

## 12. Event-Driven Architecture (EDA)

Event-driven architecture is a design approach where services communicate by producing and consuming events.

An event represents something that has already happened.

Examples:
- CommandCreated.
- SatelliteStatusChanged.
- TelemetryReceived.
- CommandAcknowledged.
- CommunicationWindowOpened.

### Event-driven workflow

```text
Command Service
      |
      | CommandCreated
      v
 Message Broker
      |
      +------------------+
      |                  |
      v                  v
Scheduling Service   Audit Service
      |
      | CommandScheduled
      v
 Message Broker
      |
      v
Transmission Service
```

### Benefits

**Loose coupling**

Services do not need direct dependencies on every other service.

**Scalability**

Consumers can be scaled independently.

**Extensibility**

New consumers can subscribe to existing events without modifying the producer.

**Resilience**

Events can remain stored while consumers are unavailable, depending on broker configuration.

**Asynchronous processing**

Long-running work does not need to block the original request.

### Challenges

- More difficult debugging.
- Eventual consistency.
- Duplicate processing.
- Event ordering.
- Schema evolution.
- Harder end-to-end workflow visibility.

---

## 13. Commands vs. Events

This distinction is extremely important in event-driven architecture.

### Command

A command requests that something happen.

Examples:
- TransmitCommand.
- SetSatelliteMode.
- ScheduleCommunicationWindow.

A command is directed toward a specific handler or service.

It can be accepted, rejected, or fail.

### Event

An event reports that something already happened.

Examples:
- CommandTransmitted.
- SatelliteModeChanged.
- CommunicationWindowScheduled.

An event is a fact that other components may consume.

### Comparison

| Command | Event |
|---|---|
| Requests an action | Reports an occurrence |
| Imperative | Descriptive |
| Directed to a handler | Published for interested consumers |
| Can be rejected | Represents something that happened |
| Example: TransmitCommand | Example: CommandTransmitted |

### Example workflow

```text
Command: TransmitCommand
       |
       v
Transmission Service
       |
       v
Event: CommandTransmitted
       |
       +------> Audit Service
       |
       +------> Dashboard Service
       |
       +------> Analytics Service
```

**Interview takeaway:** A command asks a service to do something. An event tells the system something happened.

---

## 14. Event Schema Design and Evolution

Events are contracts between services.

If one service changes its event structure, consumers may break.

### Example event

```json
{
  "event_id": "evt-123",
  "event_type": "TelemetryReceived",
  "schema_version": 1,
  "satellite_id": "SAT-001",
  "timestamp": "2026-12-24T12:00:00Z",
  "temperature": 42.5
}
```

### Important fields

- Event ID: Unique identifier.
- Event type: Identifies the event.
- Schema version: Identifies the structure.
- Entity ID: Identifies the affected resource.
- Timestamp: Indicates event time.
- Payload: Contains event-specific data.

### Schema evolution

Schemas change as applications develop.

For example, a future version might add a battery voltage field.

A safe approach is to make additive changes where possible.

### Compatibility

**Backward compatibility**

A new consumer can process older event versions.

**Forward compatibility**

An older consumer can tolerate events produced by a newer version.

**Full compatibility**

Both directions are supported.

### Common strategies

- Add optional fields.
- Avoid renaming existing fields without a migration plan.
- Avoid changing field meanings.
- Use explicit schema versions.
- Maintain a schema registry when appropriate.

### Serialization formats

Common formats include:
- JSON.
- Protocol Buffers.
- Avro.
- MessagePack.

JSON is readable and easy to debug.

Protocol Buffers and Avro offer compact serialization and structured schemas.

---

## 15. Backpressure

Backpressure is a mechanism that prevents producers from overwhelming consumers.

Imagine telemetry arrives at 100,000 messages per second, but consumers can process only 60,000 messages per second.

The backlog grows by 40,000 messages every second.

If this continues, storage and processing resources may eventually be exhausted.

### Strategies

- Slow down producers.
- Limit in-flight messages.
- Increase consumer capacity.
- Apply rate limits.
- Buffer messages durably.
- Prioritize critical messages.
- Drop or aggregate low-priority data when acceptable.

### Consumer scaling

If the broker supports parallel consumers, additional workers can increase processing capacity.

However, scaling is limited by:
- Number of partitions.
- Database capacity.
- Downstream dependencies.
- CPU and memory.
- Ordering requirements.

### Why backpressure matters

Without it, overload can spread through the system.

A slow database can cause consumers to slow down, queues to grow, and memory or storage to become exhausted.

---

## 16. Message Durability and Persistence

A messaging system may store messages in memory, on disk, or across replicated nodes.

Durability determines whether messages survive failures.

### Persistent messages

A broker persists messages to disk before considering them safely stored, subject to its configuration and acknowledgment behavior.

### Replication

Messages may be replicated across multiple broker nodes.

This improves availability if a node fails.

### Retention

Different systems handle message removal differently.

Traditional queues often remove a message after successful acknowledgment.

Kafka retains events according to configured time- or size-based retention, even after consumers process them.

This enables consumers to replay events.

### Important distinction

A message queue generally focuses on delivering work.

An event log focuses on retaining a sequence of events that consumers can independently read.

Some systems support both models.

---

## 17. The Transactional Outbox Pattern

A common distributed systems problem occurs when a service needs to update a database and publish a message.

Consider:

1. Command Service saves a command to PostgreSQL.
2. It publishes CommandCreated to Kafka.

What happens if the database write succeeds but Kafka is unavailable?

The command exists, but no event was published.

The two operations are not atomic.

### Outbox solution

The transactional outbox pattern stores the business record and an outgoing event record in the same database transaction.

```text
Command Service
      |
      v
Database Transaction
      |
      +------> Commands Table
      |
      +------> Outbox Table
                    |
                    v
              Outbox Publisher
                    |
                    v
                Message Broker
```

### Workflow

1. Begin a database transaction.
2. Insert the command.
3. Insert an outbox event.
4. Commit both changes.
5. A background publisher reads pending outbox records.
6. It publishes the events.
7. It marks published records as complete.

If the broker is unavailable, the outbox record remains available for retry.

### Important limitation

The publisher may crash after publishing but before marking the record as complete.

The event may then be published again.

Consumers must still be idempotent.

---

## 18. Event Sourcing

Event sourcing is an architectural pattern where the system stores changes as a sequence of events rather than storing only the current state.

Instead of updating a satellite record from `ACTIVE` to `SAFE`, the system stores the event:

```text
SatelliteCreated
SatelliteActivated
SatelliteModeChangedToSafe
```

The current state can be reconstructed by replaying the events.

### Example

```text
Events:
1. SatelliteCreated
2. SatelliteActivated
3. SatelliteModeChangedToSafe

Current state:
Satellite SAT-001 is in SAFE mode.
```

### Benefits

- Complete history of changes.
- Ability to reconstruct previous states.
- Supports auditing.
- Events can be replayed.
- Useful for debugging and analysis.

### Challenges

- Event storage grows over time.
- Rebuilding state can be expensive.
- Event schemas must remain compatible.
- Corrections require careful handling.
- Queries may require separate read models.

### Snapshots

A snapshot stores the state after a particular sequence of events.

Instead of replaying every event from the beginning, the application loads the latest snapshot and applies newer events.

### Event sourcing vs. event-driven architecture

These concepts are related but different.

- Event-driven architecture describes how components communicate.
- Event sourcing describes how application state is persisted.

A system can use event-driven architecture without using event sourcing.

---

## 19. Satellite Communication Considerations

Messaging becomes especially important when communication is intermittent.

A satellite may only be reachable during certain communication windows.

### Store-and-forward messaging

Store-and-forward means storing messages locally until the destination becomes reachable.

Example:

```text
Command Service
      |
      v
Durable Message Queue
      |
      | Satellite unavailable
      |
      | Wait for communication window
      |
      v
Ground Station
      |
      v
Satellite
```

### Important considerations

**Message expiration**

Not every command should remain valid forever.

A command may include an expiration timestamp.

**Priority**

Critical commands may need to be processed before routine requests.

**Deduplication**

Retries after lost acknowledgments must not cause duplicate execution.

**Ordering**

Some commands must execute in a particular sequence.

**Persistence**

Messages must survive service restarts and temporary network failures.

**Acknowledgments**

The system should distinguish between:
- Command accepted.
- Command queued.
- Command transmitted.
- Command received.
- Command executed.

These are different states.

### Delay-Tolerant Networking

Delay-Tolerant Networking (DTN) is designed for networks with long delays, intermittent connectivity, and frequent disruptions.

The Bundle Protocol allows data to be stored and forwarded between nodes when a continuous end-to-end connection is unavailable.

This is especially relevant to satellite and deep-space communication systems.

---

## 20. Choosing a Messaging Architecture

Different workloads need different messaging approaches.

| Requirement | Possible approach |
|---|---|
| Distribute background jobs | Message queue |
| Notify multiple services | Pub/sub |
| High-throughput telemetry stream | Kafka or another streaming platform |
| Durable replayable history | Event log |
| Lightweight service messaging | NATS |
| Flexible routing | RabbitMQ |
| Intermittent satellite connectivity | Durable store-and-forward queue |

### Example satellite architecture

```text
                    API Gateway
                         |
                    Command Service
                         |
                     PostgreSQL
                         |
                   Outbox Publisher
                         |
                    Message Broker
                         |
               Transmission Consumers
                         |
                    Ground Stations
                         |
                      Satellites
                         |
                   Telemetry Receiver
                         |
                    Message Broker
                         |
                Telemetry Consumers
                         |
                   Time-Series DB
```

This architecture separates:
- Command creation.
- Command delivery.
- Telemetry ingestion.
- Telemetry processing.
- Persistent storage.

Each component can scale and recover independently.

---

## 21. Common Messaging Interview Questions

### Fundamentals

1. What is a message queue?
2. What is a message broker?
3. What is the difference between a queue and a topic?
4. What is point-to-point messaging?
5. What is publish/subscribe?
6. What is the difference between synchronous and asynchronous communication?
7. Why use messaging instead of direct service-to-service calls?

### Kafka and streaming

8. What is Kafka?
9. What is a Kafka topic?
10. What is a partition?
11. Why does Kafka use partitions?
12. What is a consumer group?
13. What is an offset?
14. How does Kafka guarantee ordering?
15. What happens when a consumer fails?
16. What is the difference between a queue and an event log?

### Delivery and reliability

17. What is at-most-once delivery?
18. What is at-least-once delivery?
19. What does exactly-once processing mean?
20. Why are acknowledgments important?
21. What happens if a consumer crashes before acknowledging a message?
22. What is a dead-letter queue?
23. What is a poison message?
24. How do you handle duplicate messages?
25. How do you handle message ordering?

### Event-driven architecture

26. What is event-driven architecture?
27. What is the difference between a command and an event?
28. What is event schema evolution?
29. What is event sourcing?
30. How is event sourcing different from event-driven architecture?
31. What is the transactional outbox pattern?
32. What is backpressure?

### Practical scenarios

33. How would you design a command queue for satellites?
34. How would you prevent duplicate command execution?
35. What happens if a consumer goes offline?
36. How would you handle a growing message backlog?
37. How would you ensure events for one satellite are processed in order?
38. How would you support multiple services consuming the same telemetry event?
39. How would you recover messages after a broker failure?
40. How would you handle commands that expire before a satellite reconnects?

---

## 22. Practical Interview Exercises

### Exercise 1: Design a command messaging system

A user submits a command, and it must eventually reach a satellite.

Explain:
- Which service produces the message?
- What broker or queue would you use?
- How are messages persisted?
- How does a consumer process them?
- How are acknowledgments handled?
- How are duplicate commands prevented?
- What happens when the satellite is offline?

### Exercise 2: Design telemetry pub/sub

A telemetry service receives data and several independent services need it.

Design a system where:
- Dashboard Service updates satellite status.
- Analytics Service processes historical telemetry.
- Alert Service detects abnormal readings.
- Storage Service persists telemetry.

Explain why pub/sub is appropriate and how each consumer can process independently.

### Exercise 3: Handle consumer failure

A consumer receives a message, successfully updates a database, but crashes before acknowledging the message.

Explain:
- What happens when the message is redelivered?
- Why duplicate processing occurs.
- How idempotency prevents duplicate effects.
- How the consumer records processing state.

### Exercise 4: Handle message backlog

A telemetry producer generates 100,000 messages per second, but consumers process only 70,000.

Explain:
- Why the backlog grows.
- How you would monitor it.
- Whether adding consumers would help.
- What role partitions play.
- How backpressure could protect the system.

### Exercise 5: Handle database and broker inconsistency

A command is successfully inserted into the database, but publishing its event fails.

Explain:
- Why this happens.
- Why a normal database transaction cannot cover both systems.
- How the transactional outbox pattern solves the problem.
- Why consumers still need idempotency.

---

## 23. Knowledge Checklist

- [ ] Message queues
- [ ] Point-to-point messaging
- [ ] Publish/subscribe
- [ ] Message brokers
- [ ] RabbitMQ vs. Kafka
- [ ] Kafka topics and partitions
- [ ] Consumer groups and offsets
- [ ] Message ordering
- [ ] At-most-once and at-least-once delivery
- [ ] Exactly-once processing limitations
- [ ] Acknowledgments
- [ ] Retries and dead-letter queues
- [ ] Poison messages
- [ ] Event-driven architecture
- [ ] Commands vs. events
- [ ] Event schema evolution
- [ ] Backpressure
- [ ] Message persistence and retention
- [ ] Transactional outbox
- [ ] Event sourcing
- [ ] Store-and-forward messaging
- [ ] Delay-Tolerant Networking

---

## 24. Final Takeaway

The most important messaging concepts are:

1. **Queues:** Allow services to distribute work asynchronously.
2. **Pub/sub:** Allows multiple services to react to the same event.
3. **Message brokers:** Provide routing, persistence, delivery, and acknowledgment mechanisms.
4. **Kafka:** Uses partitions and consumer groups to support scalable event streaming.
5. **Delivery guarantees:** At-least-once delivery is common, so consumers must handle duplicates.
6. **Ordering:** Partitioning and sequence numbers help preserve meaningful event order.
7. **Event-driven architecture:** Reduces direct dependencies between services.
8. **Transactional outbox:** Prevents database updates and message publication from silently getting out of sync.
9. **Backpressure:** Prevents producers from overwhelming consumers.
10. **Store-and-forward:** Allows messaging to continue despite intermittent connectivity.

For the satellite communication interview, focus especially on **durable command queues, telemetry pub/sub, message ordering, duplicate prevention, acknowledgments, and store-and-forward delivery**.

Be prepared to explain what happens when a producer, broker, consumer, database, or satellite becomes unavailable—and how messages are preserved and eventually processed.