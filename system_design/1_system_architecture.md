# System Architecture

## 1. Introduction

System architecture describes how a software system is organized, what its major components are responsible for, and how those components communicate with one another.

The goal is to break a complex system into smaller, manageable pieces that can be developed, tested, maintained, and scaled.

For a system design interview, you should be able to:
- Identify the major components of a system.
- Define clear responsibilities for each component.
- Establish boundaries between components.
- Design interfaces for communication.
- Understand how data flows through the system.
- Choose appropriate architectural patterns.
- Explain the tradeoffs behind your decisions.

---

## 2. Requirements Gathering

Before designing a system, understand what the system needs to accomplish.

There are two major types of requirements.

### 2.1 Functional Requirements

Describe what the system must do.

Examples:
- Users can submit commands to satellites.
- Satellites send telemetry to ground stations.
- Operators can view satellite status.
- The system stores command history.
- Operators can retrieve historical telemetry.

### 2.2 Non-Functional Requirements

Describe how well the system must operate.

Examples:
- Commands must not execute more than once unintentionally.
- The system should remain operational when a ground station fails.
- Telemetry should be processed with low latency.
- The system should support thousands of satellites.
- Data must be encrypted.
- Commands must be durably stored.

### 2.3 Important Non-Functional Requirements

| Requirement | Meaning |
|---|---|
| Availability | System is operational when needed. |
| Reliability | System performs correctly over time. |
| Scalability | System handles increasing workloads. |
| Performance | System responds efficiently. |
| Durability | Stored data survives failures. |
| Security | System protects data and operations. |
| Maintainability | System is easy to modify and operate. |

### 2.4 Interview Approach

Before drawing an architecture, ask:
1. Who uses the system?
2. What are the primary operations?
3. How much data does the system process?
4. How many users or devices must it support?
5. What are the latency requirements?
6. What happens when a component fails?
7. Does the system need to operate during network outages?

---

## 3. Component-Based Architecture

A component is an independently identifiable part of a system that performs a specific responsibility.

Instead of building one enormous application, divide the system into components.

### 3.1 Example Components

For a satellite communication platform:

| Component | Responsibility |
|---|---|
| Operator UI | Allows operators to interact with satellites. |
| API Gateway | Receives and routes incoming requests. |
| Command Service | Validates and manages commands. |
| Message Queue | Stores pending work for processing. |
| Communication Scheduler | Determines when commands can be transmitted. |
| Communication Service | Handles communication with ground stations. |
| Telemetry Service | Receives and processes telemetry. |
| Database | Persists application data. |
| Monitoring Service | Tracks system health and performance. |

### 3.2 Component Boundaries

Component boundaries define where one component's responsibility ends and another begins.

A good component should have:
- A clearly defined responsibility.
- Ownership over its data or state.
- A defined interface.
- Limited dependencies on other components.
- A reason to exist independently.

Example:

The Command Service should be responsible for:
- Validating commands.
- Assigning command IDs.
- Tracking command state.
- Enforcing command permissions.

The Communication Service should be responsible for:
- Establishing communication sessions.
- Transmitting command data.
- Receiving acknowledgments.
- Handling communication-level failures.

The Command Service should not need to understand the low-level details of how a ground station transmits data.

### 3.3 Why Boundaries Matter

- Reduce coupling.
- Improve testability.
- Allow independent development.
- Allow components to scale independently.
- Prevent unrelated failures from affecting the entire system.

Important: A component boundary does not necessarily mean a separate microservice. Components can be separate modules within one application.

---

## 4. Monolithic Architecture vs. Microservices

These are two common ways to organize an application.

### 4.1 Monolithic Architecture

A monolith is an application where most or all functionality is deployed as one unit.

Example:

One application handles:
- Command processing.
- Telemetry ingestion.
- User management.
- Satellite scheduling.
- Database interactions.

**Advantages:**
- Simpler deployment.
- Easier local development.
- Easier communication between modules.
- Fewer distributed system problems.
- Often easier to debug initially.

**Disadvantages:**
- Application can become difficult to maintain.
- Components cannot easily scale independently.
- A failure may affect the entire application.
- Changes may require redeploying the whole application.

### 4.2 Microservices Architecture

A microservices architecture divides functionality into independently deployable services.

Example:
- Command Service.
- Telemetry Service.
- Scheduling Service.
- User Service.
- Communication Service.

Each service can have its own deployment lifecycle and potentially its own database.

**Advantages:**
- Independent scaling.
- Independent deployment.
- Better isolation of certain failures.
- Different technologies can be used where appropriate.
- Teams can work independently.

**Disadvantages:**
- Network communication introduces latency and failure.
- More complicated deployment and monitoring.
- Distributed transactions become difficult.
- Data consistency becomes more complicated.
- More infrastructure is required.

### 4.3 Comparison

| Category | Monolith | Microservices |
|---|---|---|
| Deployment | One application | Multiple services |
| Scaling | Usually together | Independently |
| Communication | Usually function calls | Network calls or messaging |
| Complexity | Lower initially | Higher |
| Fault isolation | More limited | Potentially better |
| Data management | Often centralized | Often decentralized |

### 4.4 When Should You Use Each?

Use a monolith when:
- The system is relatively small.
- The team is small.
- Requirements are still changing.
- Independent scaling is unnecessary.
- Simplicity is valuable.

Use microservices when:
- Components have significantly different workloads.
- Teams need independent deployment.
- Different components have distinct availability requirements.
- Independent scaling provides real value.
- Organizational or technical boundaries justify the additional complexity.

**Interview takeaway:** Don't automatically choose microservices. Start with logical component boundaries and introduce separate services when there is a concrete reason.

---

## 5. APIs and Interfaces

Components need a way to communicate.

An interface defines how one component interacts with another.

An API specifies:
- What operations are available.
- What input is required.
- What output is returned.
- What errors can occur.
- What guarantees the caller can expect.

### 5.1 Example: Command Service API

Submit a command:

`POST /satellites/{satellite_id}/commands`

Request:

```json
{
  "command_type": "ADJUST_ORBIT",
  "parameters": {
    "altitude": 500
  },
  "idempotency_key": "cmd-12345"
}
```

Response:

```json
{
  "command_id": "cmd-12345",
  "status": "QUEUED"
}
```

Retrieve command status:

`GET /commands/{command_id}`

Response:

```json
{
  "command_id": "cmd-12345",
  "status": "TRANSMITTED"
}
```

Notice that submitting a command doesn't necessarily mean the satellite has executed it.

The API should communicate exactly what the response means.

### 5.2 Common Interface Types

| Interface | Purpose |
|---|---|
| REST | HTTP-based resource-oriented APIs. |
| gRPC | High-performance remote procedure calls. |
| Message queues | Asynchronous communication. |
| WebSockets | Persistent bidirectional communication. |
| Shared libraries | In-process communication between modules. |

### 5.3 API Design Considerations

- Input validation.
- Authentication and authorization.
- Consistent error handling.
- Versioning.
- Timeouts.
- Idempotency.
- Pagination.
- Rate limiting.
- Request and response formats.

---

## 6. Synchronous vs. Asynchronous Communication

One of the most important architectural decisions is whether a component should wait for another component to finish processing.

### 6.1 Synchronous Communication

The caller sends a request and waits for a response.

Example:

```text
Operator
   |
   v
Command Service
   |
   v
Satellite Database
   |
   v
Response
```

The Command Service waits for the database operation to finish.

Common examples:
- HTTP requests.
- REST APIs.
- gRPC calls.
- Direct function calls.

**Advantages:**
- Simple request/response model.
- Immediate result.
- Easier to understand and debug for straightforward operations.

**Disadvantages:**
- Caller waits for the operation.
- Downstream failures affect the caller.
- Slow dependencies increase request latency.
- Long-running operations can cause timeouts.

### 6.2 Asynchronous Communication

The caller submits work without waiting for the entire operation to finish.

Example:

```text
Operator
   |
   v
Command Service
   |
   v
Message Queue
   |
   v
Communication Worker
   |
   v
Satellite
```

The Command Service places a command into a queue and returns a response.

The Communication Worker processes it later.

Common examples:
- Kafka.
- RabbitMQ.
- NATS.
- Background job queues.

**Advantages:**
- Components are decoupled.
- Work can be processed later.
- Temporary downstream failures can be tolerated.
- Consumers can process work independently.
- Easier to absorb bursts of traffic.

**Disadvantages:**
- More complicated state management.
- Processing may be delayed.
- Messages may be delivered more than once.
- Debugging requires tracking work across components.
- Eventual consistency becomes a consideration.

### 6.3 When Should You Use Each?

Synchronous:
- Retrieving current satellite information.
- Validating a user request.
- Querying a database.
- Performing short operations that need an immediate response.

Asynchronous:
- Transmitting commands to intermittently reachable satellites.
- Processing large telemetry batches.
- Sending notifications.
- Performing long-running background jobs.
- Processing data pipelines.

### 6.4 Important Concept: Acknowledgment

An acknowledgment indicates that a message or operation has reached a particular stage.

For example, when a Command Service returns `QUEUED`, it might mean the command has been durably accepted, not that it has been transmitted.

You should distinguish:
- Request accepted.
- Message persisted.
- Message consumed.
- Command transmitted.
- Satellite received command.
- Satellite executed command.

---

## 7. Data Flow and System Interaction

Data flow describes how information moves through the architecture.

When designing a system, understand both the components and the interactions between them.

### 7.1 Sending a Command to a Satellite

```text
1. Operator submits command
          |
          v
2. API Gateway receives request
          |
          v
3. Command Service validates request
          |
          v
4. Command is stored in database
          |
          v
5. Command is published to queue
          |
          v
6. Scheduler selects transmission window
          |
          v
7. Communication Service transmits command
          |
          v
8. Satellite receives command
          |
          v
9. Satellite sends acknowledgment
          |
          v
10. Command status is updated
```

### 7.2 Receiving Telemetry

```text
1. Satellite generates telemetry
          |
          v
2. Ground station receives transmission
          |
          v
3. Communication Service receives data
          |
          v
4. Telemetry Service validates and decodes it
          |
          v
5. Telemetry is published to a processing pipeline
          |
          v
6. Data is stored in time-series storage
          |
          v
7. Operator dashboard displays telemetry
```

### 7.3 Important Questions

- Which component initiates the interaction?
- Is the interaction synchronous or asynchronous?
- Where is the data persisted?
- What happens if the receiving component is unavailable?
- How does the sender know whether processing succeeded?
- How are duplicate messages handled?
- How is the operation tracked across services?

---

## 8. Architectural Patterns

These are common approaches to organizing system interactions.

### 8.1 Layered Architecture

Organizes an application into layers.

Example:

```text
Presentation Layer
        |
Application Layer
        |
Business Logic Layer
        |
Data Access Layer
        |
Database
```

Each layer has a specific responsibility.

Useful when:
- Building traditional applications.
- Separating business logic from infrastructure.
- Improving maintainability and testability.

### 8.2 Event-Driven Architecture

Components communicate through events.

Example:

```text
Command Service
       |
       v
CommandSubmitted Event
       |
       v
Message Broker
       |
       +------> Scheduler
       |
       +------> Audit Service
       |
       +------> Notification Service
```

A producer publishes an event. Multiple consumers can independently react to it.

Useful when:
- Multiple components need the same information.
- Components should be loosely coupled.
- Work should happen asynchronously.

### 8.3 Producer-Consumer Pattern

One component produces work, and another consumes it.

```text
Producer
   |
   v
Queue
   |
   v
Consumer
```

Useful when:
- Processing work asynchronously.
- Handling traffic spikes.
- Separating data ingestion from processing.

### 8.4 Client-Server Architecture

A client requests a service from a server.

Examples:
- Browser and web server.
- Operator dashboard and backend API.
- Ground station controller and communication server.

### 8.5 Pipeline Architecture

Data passes through multiple processing stages.

Example:

```text
Receive Data
     |
     v
Validate
     |
     v
Decode
     |
     v
Transform
     |
     v
Store
     |
     v
Analyze
```

Useful for:
- Telemetry processing.
- Data ingestion.
- Image processing.
- Log processing.

---

## 9. State Management and Ownership

State is information that a system needs to remember between operations.

Examples:
- Current satellite status.
- Pending commands.
- Command execution history.
- Ground station availability.
- User permissions.

A key architectural decision is determining which component owns each piece of state.

### 9.1 Example

| State | Owner |
|---|---|
| Command lifecycle | Command Service |
| Satellite schedule | Scheduling Service |
| Communication session | Communication Service |
| Telemetry history | Telemetry Service |
| User permissions | Identity Service |

The component that owns the state should generally be responsible for modifying it.

Other components interact through defined APIs or events instead of directly modifying another component's internal data.

### 9.2 Why Ownership Matters

Without clear ownership:
- Multiple services may update the same record.
- Data can become inconsistent.
- Business rules become duplicated.
- Changes become harder to coordinate.

---

## 10. Coupling and Cohesion

These are two fundamental software architecture concepts.

### 10.1 Coupling

Coupling describes how dependent components are on each other.

High coupling:
- Components depend on internal implementation details.
- Changes in one component require changes in others.
- Components are difficult to test independently.

Low coupling:
- Components communicate through defined interfaces.
- Implementation details are hidden.
- Components can change independently.

### 10.2 Cohesion

Cohesion describes how closely related the responsibilities within a component are.

High cohesion:
- A component has a focused responsibility.
- Its functionality belongs together.

Low cohesion:
- A component handles unrelated responsibilities.
- It becomes difficult to understand and maintain.

**Goal: High cohesion and low coupling.**

Example:

A Telemetry Service should handle telemetry ingestion, decoding, and validation. It shouldn't also manage user authentication, command scheduling, and billing.

---

## 11. Design Tradeoffs

System design is not about finding one perfect architecture. It's about making decisions based on requirements.

| Decision | Option A | Option B |
|---|---|---|
| Architecture | Monolith | Microservices |
| Communication | Synchronous | Asynchronous |
| Data access | Shared database | Database per service |
| Processing | Real-time | Batch |
| Integration | Direct API calls | Message broker |
| Deployment | Single deployment | Independent deployments |

For each decision, understand:
1. What problem does each option solve?
2. What are the advantages?
3. What are the disadvantages?
4. What requirements would make you choose one over the other?

---

## 12. Common Interview Questions

### Fundamentals
1. What is system architecture?
2. What is a component?
3. What are component boundaries?
4. What makes a good component boundary?
5. What is coupling?
6. What is cohesion?
7. What is the difference between an API and an implementation?

### Architecture Decisions
8. What is the difference between a monolith and microservices?
9. When would you choose a monolith?
10. When would you split an application into multiple services?
11. What are the disadvantages of microservices?
12. How do you decide which components should communicate?

### Communication
13. What is synchronous communication?
14. What is asynchronous communication?
15. When would you use a message queue?
16. What happens when a downstream service is unavailable?
17. How do you prevent a slow service from affecting the entire system?

### Design Application
18. How would you design a command delivery system?
19. How would you separate command processing from communication?
20. How would you organize a telemetry ingestion pipeline?
21. Which components should own satellite state?
22. How would you design a system that supports multiple ground stations?

---

## 13. Practical Exercise: Design a Satellite Communication System

**Prompt:**

Design a system that allows operators to send commands to satellites and receive telemetry.

Try to identify the architecture before thinking about specific technologies.

### Step 1: Identify Requirements

Functional:
- Submit commands.
- Receive telemetry.
- View satellite status.
- Track command execution.

Non-functional:
- Reliable command delivery.
- Intermittent connectivity support.
- High availability.
- Secure communication.
- Scalable telemetry ingestion.

### Step 2: Identify Components

Fill in the components you would create and their responsibilities.

| Component | Responsibility |
|---|---|
| Operator UI | |
| API Gateway | |
| Command Service | |
| Message Queue | |
| Scheduler | |
| Communication Service | |
| Telemetry Service | |
| Database | |

### Step 3: Define Communication

For each interaction, decide:
- Synchronous or asynchronous?
- What protocol or interface?
- What happens if the request fails?

### Step 4: Define State Ownership

Decide which component owns:
- Command state.
- Satellite status.
- Telemetry history.
- Ground station availability.

### Step 5: Explain Your Tradeoffs

Be prepared to explain:
- Why you chose your architecture.
- Why you chose certain component boundaries.
- Why you used queues or direct API calls.
- What you would change as the system scales.

---

## 14. Knowledge Checklist

You should be able to explain these concepts without notes:

- [ ] Functional vs. non-functional requirements.
- [ ] Component-based architecture.
- [ ] Component boundaries.
- [ ] Monolith vs. microservices.
- [ ] APIs and interfaces.
- [ ] Synchronous vs. asynchronous communication.
- [ ] Data flow.
- [ ] Event-driven architecture.
- [ ] Producer-consumer pattern.
- [ ] Layered architecture.
- [ ] State ownership.
- [ ] Coupling vs. cohesion.
- [ ] Architectural tradeoffs.

## 15. Final Takeaway

System architecture is about breaking a complex system into components with clear responsibilities, defining how those components communicate, and making decisions that satisfy the system's functional and non-functional requirements.

You should be able to take a vague problem, identify the major components, draw how they interact, and explain why you organized them that way.