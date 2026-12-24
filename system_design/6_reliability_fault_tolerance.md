# Reliability & Fault Tolerance

## 1. What Reliability Means

Reliability is a system's ability to continue providing correct, useful behavior over time, including when components fail.

Fault tolerance is the ability to continue operating despite failures in individual components.

A reliable system does not necessarily prevent every failure. Instead, it:
- Detects failures.
- Limits their impact.
- Recovers automatically when possible.
- Preserves important data.
- Degrades gracefully when full functionality is unavailable.

For a satellite communication system, this is especially important because:
- Satellites may temporarily lose connectivity with ground stations.
- Links may have high latency or packet loss.
- Hardware and software components can fail independently.
- Commands may be delayed, duplicated, or delivered out of order.
- Some operations may be impossible to retry safely.

The key idea:

**Assume failures will happen. Design the system so that failures are isolated, detected, and recoverable.**

---

## 2. Availability and Reliability Metrics

### Availability

Availability measures the percentage of time a system is operational and accessible.

\[
Availability = \frac{Uptime}{Uptime + Downtime}
\]

Common availability targets:

| Availability | Approximate downtime per year |
|---|---:|
| 99% | 3.65 days |
| 99.9% | 8.76 hours |
| 99.99% | 52.6 minutes |
| 99.999% | 5.26 minutes |

Each additional nine becomes increasingly expensive to achieve.

Availability is not the same as correctness. A service can respond successfully while returning incorrect data.

### Reliability

Reliability measures the probability that a system performs correctly for a specified period.

For example, a command service might be available but unreliable if it occasionally executes commands twice.

### MTBF and MTTR

Two useful operational metrics:

- **MTBF (Mean Time Between Failures):** Average time between system failures.
- **MTTR (Mean Time To Recovery):** Average time required to restore service after a failure.

A system can improve availability by:
- Increasing MTBF through better hardware and software.
- Decreasing MTTR through automated recovery and operational procedures.

### SLI, SLO, and SLA

- **SLI:** A measurable indicator of system behavior, such as request success rate or latency.
- **SLO:** An internal reliability target, such as 99.9% successful requests over 30 days.
- **SLA:** A contractual reliability commitment to customers.

Example:

- SLI: Percentage of valid commands successfully processed.
- SLO: 99.95% successful processing over a rolling 30-day period.
- SLA: Contractual availability commitment with defined remedies.

An important distinction: an HTTP endpoint returning `200 OK` does not necessarily mean the command was successfully executed by the satellite.

---

## 3. Redundancy and Replication

Redundancy means having multiple components capable of performing the same function.

The goal is to avoid a single component failure taking down the entire system.

### Active-passive redundancy

One component handles requests while another waits as a standby.

If the active component fails:
1. The system detects the failure.
2. The standby becomes active.
3. Traffic is redirected to the new active component.

Advantages:
- Relatively simple architecture.
- Clear ownership of writes.
- Useful for databases and critical services.

Disadvantages:
- Standby resources may be underutilized.
- Failover can take time.
- State synchronization is necessary.

### Active-active redundancy

Multiple components process requests simultaneously.

Advantages:
- Better resource utilization.
- Can handle higher traffic.
- Failures may be less disruptive.

Disadvantages:
- Requires coordination.
- Concurrent writes can create conflicts.
- Routing and consistency become more complicated.

### Replication

Replication maintains copies of data across multiple machines.

Common approaches:

**Synchronous replication**
- A write is not considered committed until the required replicas acknowledge it.
- Provides stronger durability guarantees.
- Can increase write latency.
- May reduce availability if replicas are unreachable.

**Asynchronous replication**
- The primary acknowledges the write before replicas receive it.
- Lower latency.
- Replicas may temporarily contain stale data.
- Recent writes can be lost if the primary fails before replication completes.

The choice depends on how important consistency and durability are relative to availability and latency.

### Example: Satellite command history

Suppose a ground control system stores commands before sending them to a satellite.

You might replicate the command database across two availability zones.

If one database instance fails, the other can continue serving requests.

However, you must also ensure that:
- A command is not dispatched twice during failover.
- The new primary has the latest committed command state.
- The system knows whether a command was queued, transmitted, acknowledged, or executed.

Redundancy alone does not solve these problems. Application-level correctness still matters.

---

## 4. Failure Detection and Health Checks

A system needs to distinguish between healthy, unhealthy, and unreachable components.

### Health checks

A health endpoint can report whether a service is functioning.

Two common types:

**Liveness check**
- Is the process alive?
- Should the process be restarted?

**Readiness check**
- Is the service ready to receive traffic?
- Does it have access to required dependencies?

For example, a service may be alive but not ready because its database connection is unavailable.

### Heartbeats

A heartbeat is a periodic signal indicating that a component is still operating.

Example:
- Satellite sends a heartbeat every 10 seconds.
- Ground station expects a heartbeat within a configured interval.
- If multiple heartbeats are missed, the system marks the satellite as potentially unreachable.

Important: missing a heartbeat does not prove a component has failed.

The network itself may be delayed or unavailable.

### Failure detection tradeoffs

A short timeout:
- Detects failures quickly.
- Can incorrectly classify slow components as failed.

A long timeout:
- Reduces false positives.
- Delays recovery.

In distributed systems, failure detection is inherently imperfect because network delays can resemble component failures.

For satellite communication, detection thresholds should account for expected communication windows and link characteristics.

---

## 5. Timeouts, Retries, and Exponential Backoff

### Timeouts

Every network operation should have a timeout.

Without a timeout, a request might wait indefinitely for an unavailable service.

Example:

A ground control service sends a request to a command-processing service.

If no response arrives within two seconds, the request times out.

The timeout should reflect:
- Expected network latency.
- Service processing time.
- End-to-end latency requirements.
- Whether the operation is safe to retry.

### Retries

Retries allow a system to recover from temporary failures.

For example:
- A database connection temporarily fails.
- A network request is dropped.
- A service is briefly overloaded.

However, retries can make an outage worse.

Imagine a service receiving 1,000 requests per second. It becomes overloaded, causing requests to time out. Every client retries immediately.

Now the service receives 2,000 requests per second, making the overload worse.

This is called a retry storm.

### Exponential backoff

Instead of retrying immediately, progressively increase the delay between attempts.

\[
delay = \min(initialDelay \times 2^{attempt}, maxDelay)
\]

Example:

| Attempt | Delay |
|---|---:|
| 1 | 100 ms |
| 2 | 200 ms |
| 3 | 400 ms |
| 4 | 800 ms |
| 5 | 1,600 ms |

In practice, add **jitter**, which introduces randomness into retry delays.

Without jitter, many clients may retry at exactly the same time.

### Retry only when appropriate

Good retry candidates:
- Temporary network failures.
- Rate limits with a retry instruction.
- Temporary service unavailability.

Dangerous retry candidates:
- A command that may already have executed.
- A payment or financial transaction without idempotency.
- An operation that cannot safely be repeated.

A timeout does not mean the operation failed. It means the caller did not receive a response in time.

This distinction is critical.

---

## 6. Idempotency and Duplicate Prevention

An operation is idempotent if performing it multiple times has the same effect as performing it once.

For example:

`SET temperature = 20`

Executing this command multiple times results in the same final state.

Compare that with:

`INCREMENT temperature by 1`

Executing it multiple times changes the result each time.

### Why idempotency matters

Consider this sequence:

1. Ground control sends a command to a satellite.
2. The satellite executes the command.
3. The acknowledgment is lost.
4. Ground control assumes the command failed.
5. Ground control retries the command.

The satellite may execute the same command twice.

### Idempotency keys

Assign each operation a unique identifier.

Example:

```text
command_id: 8f72a1
satellite_id: SAT-04
operation: SET_MODE
target_mode: SAFE
```

The receiving system tracks processed command IDs.

When a duplicate arrives:
- It recognizes the existing ID.
- It does not execute the operation again.
- It returns the previously recorded result or current status.

### Exactly-once execution

Exactly-once delivery and exactly-once execution are different concepts.

A network cannot generally guarantee that a message is delivered exactly once under arbitrary failures.

A practical design is:
- Allow messages to be delivered at least once.
- Give every operation a unique ID.
- Deduplicate requests.
- Persist execution state.
- Make side effects idempotent where possible.

This produces effectively-once behavior for the operation.

For critical commands, the receiver should persist the command ID and execution state before acknowledging successful processing.

---

## 7. Circuit Breakers

A circuit breaker prevents a failing dependency from continuously receiving requests.

It has three common states:

### Closed
Requests flow normally.

Failures are monitored.

### Open
The failure threshold has been exceeded.

Requests are rejected immediately instead of being sent to the unhealthy dependency.

This prevents additional load from making the failure worse.

### Half-open
After a cooldown period, a small number of test requests are allowed.

If they succeed, the circuit closes.

If they fail, it opens again.

<text weight="medium" color="secondary" size="sm">Conceptual state transitions</text>

```text
       Failures exceed threshold
CLOSED --------------------------> OPEN
  ^                                  |
  |                                  |
  | Successful test                  | Cooldown expires
  |                                  v
  +----------------------------- HALF-OPEN
                         Test fails |
                                    v
                                   OPEN
```

### Example

A command service depends on a telemetry service.

If telemetry becomes unavailable, repeatedly calling it may consume resources and increase latency.

A circuit breaker can temporarily stop those calls.

The command service may still accept and persist commands while telemetry recovers, provided it can safely operate without the dependency.

A circuit breaker does not fix the dependency. It protects the rest of the system from its failure.

---

## 8. Bulkheads and Fault Isolation

Bulkheads prevent a failure in one part of a system from consuming resources needed by other parts.

The name comes from ship compartments: damage to one compartment should not sink the entire ship.

### Examples

**Separate thread pools**
- A slow external service cannot consume every worker thread.

**Separate connection pools**
- One database dependency cannot exhaust all database connections.

**Resource limits**
- One customer or satellite cannot consume unlimited CPU, memory, or queue capacity.

**Service isolation**
- Telemetry processing and command execution operate independently.

### Example: Satellite platform

Suppose the platform handles:
- Command dispatch.
- Telemetry ingestion.
- Health monitoring.
- Data analytics.

If analytics becomes overloaded, it should not prevent emergency commands from being processed.

You can isolate these workloads using:
- Separate worker pools.
- Separate queues.
- Independent resource limits.
- Priority scheduling.

This is particularly important when some operations are safety-critical.

---

## 9. Graceful Degradation

Graceful degradation means preserving essential functionality when some components are unavailable.

Instead of the entire system failing, nonessential features are disabled or reduced.

Examples:

| Failure | Degraded behavior |
|---|---|
| Analytics unavailable | Continue command processing |
| Telemetry delayed | Display last known telemetry with its timestamp |
| One ground station offline | Route through another available station |
| External reporting service unavailable | Store reports for later delivery |
| High system load | Reduce low-priority processing |

### Design considerations

Identify:
1. Which functions are essential?
2. Which functions can be delayed?
3. Which functions can be temporarily disabled?
4. What data must remain available?
5. What behavior is safe when information is stale?

A system should never silently present stale data as current.

For example, if a satellite's last telemetry update was received 20 minutes ago, the interface should clearly communicate that timestamp.

---

## 10. Disaster Recovery, Backups, RPO, and RTO

Reliability is not just about individual service failures. It also includes major incidents such as:
- Data center outages.
- Database corruption.
- Accidental deletion.
- Software deployment failures.
- Regional network outages.

### Backups

Backups provide a way to recover data after loss or corruption.

Common approaches:

**Full backup**
- Copies the entire dataset.
- Simple to restore.
- Can be expensive and time-consuming.

**Incremental backup**
- Copies changes since the previous backup.
- Efficient storage usage.
- Restoration may require multiple backup sets.

**Point-in-time recovery**
- Uses backups and transaction logs to restore data to a particular moment.

Backups should be:
- Stored independently of the primary system.
- Protected against accidental deletion.
- Regularly tested.
- Monitored for successful completion.

A backup that has never been restored is not a proven recovery mechanism.

### RPO: Recovery Point Objective

RPO defines the maximum acceptable amount of data loss measured in time.

Example:

An RPO of five minutes means the system should be able to recover with no more than five minutes of lost data.

### RTO: Recovery Time Objective

RTO defines the maximum acceptable time to restore service.

Example:

An RTO of 30 minutes means the system should be operational again within 30 minutes of an incident.

| Metric | Question |
|---|---|
| RPO | How much data can we afford to lose? |
| RTO | How long can the system remain unavailable? |

For a satellite command system, losing command history may be unacceptable even if the service can be restored quickly.

Different data types may have different recovery requirements.

---

## 11. Load Shedding and Backpressure

A system can become unreliable when incoming traffic exceeds its processing capacity.

### Load shedding

Load shedding intentionally rejects or drops lower-priority work to preserve critical functionality.

Example:

During a telemetry spike:
- Continue processing emergency commands.
- Preserve high-priority telemetry.
- Drop or defer nonessential analytics.

The objective is to prevent overload from cascading through the system.

### Backpressure

Backpressure communicates that a downstream component cannot accept more work.

For example:
1. A telemetry ingestion service receives data.
2. It publishes messages to a processing queue.
3. Consumers cannot keep up.
4. Queue depth increases.
5. The ingestion service slows down or limits incoming work.

Without backpressure, queues can grow until memory or storage is exhausted.

### Queue limits

Queues should have:
- Maximum capacity.
- Retention policies.
- Monitoring.
- Overflow behavior.
- Priority handling where necessary.

A queue is not an infinite buffer.

---

## 12. Deployment Reliability

Software deployments are another major source of outages.

A new version may introduce:
- Bugs.
- Performance regressions.
- Memory leaks.
- Database incompatibilities.
- Protocol incompatibilities.

### Rolling deployment

Gradually replace old instances with new instances.

Advantages:
- No need to replace every instance simultaneously.
- Limits the number of instances affected by a bad release.

Disadvantages:
- Old and new versions must coexist.
- Requires backward-compatible interfaces and schemas.

### Blue-green deployment

Maintain two environments:
- Blue: current production version.
- Green: new version.

Deploy and test the new version in green, then switch traffic.

If the new version fails, switch back to blue.

### Canary deployment

Release a new version to a small percentage of traffic first.

Monitor:
- Error rates.
- Latency.
- CPU and memory.
- Business-level success metrics.

If the canary behaves correctly, gradually increase traffic.

### Rollback

A rollback restores a previous known-good version.

However, application rollback does not automatically reverse database changes.

Database migrations should be designed carefully:
- Prefer backward-compatible changes.
- Avoid removing fields immediately.
- Support old and new application versions during transitions.
- Separate schema expansion from destructive cleanup.

For embedded or remote systems, deployments may also need staged rollout, compatibility checks, and a way to recover devices that lose connectivity during an update.

---

## 13. Observability and Incident Response

You cannot reliably operate a system you cannot understand.

Observability is the ability to infer internal system behavior from external outputs.

Three major pillars:

### Logs

Logs record discrete events.

Example:

```text
timestamp: 2026-12-24T15:30:00Z
level: ERROR
service: command-dispatch
command_id: 8f72a1
satellite_id: SAT-04
event: acknowledgment_timeout
```

Useful logs should include:
- Timestamp.
- Severity.
- Service or component.
- Request or command ID.
- Relevant context.
- Error details.

Avoid logging secrets or sensitive command payloads.

### Metrics

Metrics provide numerical measurements over time.

Examples:
- Request rate.
- Error rate.
- Request latency.
- Queue depth.
- CPU and memory usage.
- Retry count.
- Satellite communication success rate.
- Time since last telemetry update.

### Distributed tracing

Tracing follows a request across multiple services.

For example:

```text
Ground Control API
       |
       v
Command Service
       |
       v
Command Queue
       |
       v
Ground Station Gateway
       |
       v
Satellite
```

A trace helps identify where latency or failure occurred.

Use correlation IDs to connect logs, metrics, and traces across services.

### Alerting

Alerts should identify actionable problems.

Examples:
- Command failure rate exceeds threshold.
- Queue depth grows continuously.
- Database replication lag exceeds limit.
- Satellite communication has been unavailable beyond its expected window.
- Disk capacity approaches its limit.

Avoid alerting on every minor error. Too many alerts create alert fatigue.

### Incident response

A good incident process includes:
1. Detect the problem.
2. Determine its scope.
3. Identify affected functionality.
4. Mitigate immediate impact.
5. Restore normal operation.
6. Verify data integrity.
7. Investigate the root cause.
8. Add preventative improvements.

A postmortem should focus on understanding system conditions and improving defenses, not assigning blame.

---

## 14. Designing Reliability for a Satellite Communication System

Consider a system with the following components:

```text
                 Ground Control
                       |
                       v
                 API Gateway
                       |
                       v
                Command Service
                       |
                       v
                 Durable Queue
                       |
                       v
               Ground Station
                       |
                       v
                    Satellite
                       |
                       v
                Telemetry Link
                       |
                       v
              Telemetry Ingestion
                       |
                       v
                 Message Queue
                       |
                       v
               Telemetry Storage
```

### Potential failure scenarios

**Scenario 1: Satellite is temporarily unreachable**

Problem:
- Command service attempts to send a command.
- Satellite is outside communication range.

Solution:
- Persist the command.
- Mark it as pending transmission.
- Wait for a communication window.
- Retry transmission when connectivity returns.
- Track the command's delivery and execution status.

Do not treat a temporary communication gap as a permanent failure.

**Scenario 2: Ground station fails**

Problem:
- The primary ground station becomes unavailable.

Solution:
- Detect the failure.
- Route through another available ground station if possible.
- Keep commands persisted until transmission is possible.
- Prevent multiple stations from independently dispatching the same command.

**Scenario 3: Acknowledgment is lost**

Problem:
- Satellite executes a command.
- The acknowledgment never reaches ground control.

Solution:
- Retry using the same command ID.
- Deduplicate at the receiving system.
- Return the existing execution status.
- Avoid executing the operation twice.

**Scenario 4: Telemetry ingestion becomes overloaded**

Problem:
- Satellite sends a large volume of telemetry.
- Consumers cannot process it quickly enough.

Solution:
- Buffer telemetry in a durable queue.
- Apply backpressure.
- Prioritize important telemetry.
- Scale consumers horizontally.
- Monitor queue depth and processing lag.

**Scenario 5: Database becomes unavailable**

Problem:
- Command service cannot access its primary database.

Solution:
- Fail over to a healthy replica if appropriate.
- Ensure committed command state is preserved.
- Avoid accepting commands that cannot be durably recorded.
- Recover and reconcile state after the database returns.

**Scenario 6: New software version introduces a bug**

Problem:
- A deployment causes command processing failures.

Solution:
- Use canary deployment.
- Monitor command success and latency.
- Automatically stop rollout when thresholds are exceeded.
- Roll back to the previous version.
- Verify that database and message state remain consistent.

---

## 15. Reliability Design Checklist

When designing a system, ask:

### Failure detection
- How does the system know a component has failed?
- Are health checks and heartbeats available?
- Can network delay be mistaken for failure?

### Recovery
- Can the system restart failed components?
- Is there a backup instance?
- Can traffic be redirected?
- How long does recovery take?

### Data safety
- Can data be lost during failover?
- Are backups available?
- Are operations idempotent?
- Can duplicate messages cause incorrect behavior?

### Isolation
- Can one failing service affect unrelated services?
- Are worker pools and queues isolated?
- Are critical operations prioritized?

### Overload
- What happens when incoming traffic exceeds capacity?
- Are queues bounded?
- Is backpressure implemented?
- Can the system shed noncritical work?

### Operations
- Are logs, metrics, and traces available?
- Are alerts actionable?
- Can deployments be rolled back?
- Have disaster recovery procedures been tested?

---

## 16. Interview Questions You Should Be Able to Answer

### Fundamentals

1. What is the difference between reliability and availability?
2. What is the difference between MTBF and MTTR?
3. What does 99.99% availability mean?
4. What are SLI, SLO, and SLA?
5. What is a single point of failure?
6. Why is redundancy important?
7. What is the difference between active-active and active-passive architectures?

### Failure handling

8. Why should every network request have a timeout?
9. Why can retries make an outage worse?
10. What is exponential backoff?
11. Why is jitter important?
12. What is a circuit breaker?
13. What is a bulkhead?
14. What is graceful degradation?
15. What is the difference between liveness and readiness checks?

### Data correctness

16. What is idempotency?
17. Why is exactly-once delivery difficult?
18. How would you prevent a command from executing twice?
19. What happens if a database primary fails during a write?
20. What is the difference between synchronous and asynchronous replication?

### Recovery and operations

21. What is the difference between RPO and RTO?
22. Why should backups be tested?
23. What is a canary deployment?
24. How does blue-green deployment work?
25. What is backpressure?
26. How would you prevent one overloaded service from affecting the entire system?
27. What metrics would you monitor for a satellite communication system?

---

## 17. Practice Exercises

### Exercise 1: Lost acknowledgment

A ground station sends a command to a satellite. The satellite executes it, but the acknowledgment is lost.

The ground station retries the command.

**Explain how you would prevent duplicate execution.**

Strong answer should mention:
- Unique command IDs.
- Persistent deduplication state.
- Idempotent operations.
- Recording execution status.
- Returning the existing result for duplicate commands.

### Exercise 2: Database failure

Your command service uses a primary database and one replica.

The primary fails while processing a command.

**How should the system recover?**

Consider:
- Whether the write was committed.
- Whether replication completed.
- How a new primary is selected.
- How to avoid split brain.
- How to reconcile uncertain command status.

### Exercise 3: Overloaded telemetry pipeline

A satellite begins sending telemetry faster than your consumers can process it.

**How would you prevent the system from becoming unavailable?**

Consider:
- Durable buffering.
- Queue limits.
- Backpressure.
- Consumer scaling.
- Priority levels.
- Load shedding.
- Monitoring processing lag.

### Exercise 4: Regional outage

Your primary ground control region becomes unavailable.

**How would you keep the system operational?**

Consider:
- Multi-region deployment.
- Replicated data.
- Traffic routing.
- Failover.
- Split-brain prevention.
- Recovery objectives.
- Operational procedures.

### Exercise 5: Reliability tradeoffs

A system must execute critical commands reliably, but satellite connectivity is intermittent.

**Would you prioritize availability or consistency? Explain your decision.**

A strong answer recognizes that the answer depends on the operation.

For example:
- Accepting and durably storing a command may remain available during a satellite outage.
- Confirming that the satellite executed the command requires communication with the satellite.
- The system must not report execution success before it has evidence of execution.

---

## 18. How to Structure a Reliability Interview Answer

When asked how you would make a system reliable, avoid immediately listing technologies.

Use this structure:

**1. Identify critical functionality**

Determine what absolutely must continue working.

For a satellite system, command integrity may be more important than analytics availability.

**2. Identify failure scenarios**

Consider:
- Network failures.
- Hardware failures.
- Database failures.
- Service crashes.
- Overload.
- Software bugs.
- Regional outages.

**3. Explain detection**

Describe how the system identifies a failure using health checks, heartbeats, timeouts, and metrics.

**4. Explain containment**

Use:
- Bulkheads.
- Circuit breakers.
- Resource limits.
- Load shedding.
- Service isolation.

**5. Explain recovery**

Use:
- Retries with backoff.
- Redundancy.
- Failover.
- Durable queues.
- Backups.
- Automated restart and rollback.

**6. Protect correctness**

Discuss:
- Idempotency.
- Deduplication.
- Persistent state.
- Ordering requirements.
- Consistency guarantees.

**7. Explain how you verify reliability**

Discuss:
- Monitoring.
- Alerts.
- Failure injection.
- Recovery testing.
- SLOs.
- Disaster recovery exercises.

The strongest answers explain not just how a system recovers, but how it avoids corrupting data or performing an operation twice while recovering.

---

## 19. Key Takeaways

- Reliability means maintaining correct behavior despite failures.
- Availability measures whether a system is accessible.
- Redundancy reduces single points of failure.
- Health checks and heartbeats help detect problems.
- Timeouts prevent operations from waiting indefinitely.
- Retries need exponential backoff and jitter.
- Idempotency protects against duplicate operations.
- Circuit breakers and bulkheads contain failures.
- Graceful degradation preserves essential functionality.
- RPO measures acceptable data loss; RTO measures acceptable recovery time.
- Backpressure and load shedding protect overloaded systems.
- Observability helps detect and diagnose problems.
- Reliability requires testing failure scenarios, not just normal operation.

**The central interview principle: Design for partial failure. A component going down should not automatically mean the entire system goes down, and recovering from a failure should never compromise data correctness.**