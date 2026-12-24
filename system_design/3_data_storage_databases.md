# Data Storage & Databases

## 1. Introduction

A database is a system for storing, organizing, retrieving, and managing data.

In a distributed system, databases allow different services to persist information and access it when needed.

For a satellite communication system, you might need to store:

- Satellite status and health information.
- Telemetry readings and sensor data.
- Commands sent to satellites.
- Command execution results.
- User accounts and permissions.
- Historical communication logs.
- Configuration and orbital information.

The important question is not simply *which database should you use?* It is:

**What kind of data are you storing, how will it be accessed, and what guarantees does the system need?**

---

## 2. Relational Databases (SQL)

A relational database organizes data into tables consisting of rows and columns.

Each table represents an entity, and relationships between tables are established using keys.

### Example

Consider a satellite management system.

**Satellites table**

| satellite_id | name | status |
|---|---|---|
| 1 | SAT-001 | Active |
| 2 | SAT-002 | Offline |

**Commands table**

| command_id | satellite_id | command_type |
|---|---|---|
| 101 | 1 | Adjust Orbit |
| 102 | 1 | Capture Image |
| 103 | 2 | Reboot |

The `satellite_id` in the Commands table references the Satellites table.

This is called a **foreign key**.

### Important concepts

- **Primary key:** Uniquely identifies a row.
- **Foreign key:** References a row in another table.
- **Schema:** Defines the structure of the database.
- **Index:** Improves the speed of queries.
- **Join:** Combines related data from multiple tables.
- **Constraint:** Enforces rules on stored data.

### Example SQL

```sql
SELECT *
FROM Commands
WHERE satellite_id = 1;
```

This retrieves all commands associated with satellite 1.

### Advantages

- Strong consistency guarantees.
- Structured data and well-defined schemas.
- Supports complex queries and joins.
- Supports transactions.
- Enforces relationships and constraints.

### Disadvantages

- Schema changes can require careful migrations.
- Horizontal scaling can be more complicated.
- Not always ideal for massive volumes of unstructured or rapidly changing data.

### When to use SQL

Use relational databases when data has clear relationships and correctness is important.

Examples:
- User accounts.
- Satellite configurations.
- Command records.
- Access permissions.
- Financial or operational transactions.

Common relational databases include:

- PostgreSQL
- MySQL
- Microsoft SQL Server
- SQLite

---

## 3. NoSQL Databases

NoSQL databases are designed for data models that do not necessarily fit traditional relational tables.

They are often useful when handling large volumes of data, flexible schemas, or specialized access patterns.

There are several major types.

### 3.1 Document databases

Store data as documents, commonly in JSON-like structures.

Example:

```json
{
  "satellite_id": "SAT-001",
  "status": "active",
  "temperature": 42.5,
  "position": {
    "latitude": 35.2,
    "longitude": -120.4
  }
}
```

Advantages:
- Flexible schema.
- Natural fit for nested data.
- Easy to represent application objects.

Disadvantages:
- Relationships and joins may be less convenient.
- Data duplication can occur.
- Consistency guarantees depend on the database.

Examples: MongoDB, Couchbase.

### 3.2 Key-value databases

Store data as a key associated with a value.

Example:

```text
Key: satellite:SAT-001:status
Value: active
```

Advantages:
- Very fast lookups by key.
- Simple data model.
- Useful for caching and session storage.

Disadvantages:
- Limited querying by arbitrary fields.
- Not designed for complex relationships.

Examples: Redis, Amazon DynamoDB (which also supports richer data models).

### 3.3 Wide-column databases

Organize data into rows and column families, allowing efficient access to large distributed datasets.

Useful for:
- Large-scale telemetry.
- Time-series-like workloads.
- High-volume distributed writes.

Examples: Apache Cassandra, Apache HBase.

### 3.4 Graph databases

Represent data as nodes and relationships (edges).

Useful when relationships are central to the application.

Example:
- Satellite A communicates with Ground Station B.
- Ground Station B connects to Network C.
- Network C routes commands to Satellite D.

Examples: Neo4j, Amazon Neptune.

### SQL vs. NoSQL

| Feature | SQL | NoSQL |
|---|---|---|
| Data model | Tables | Document, key-value, graph, etc. |
| Schema | Typically fixed | Often flexible |
| Relationships | Strong relational support | Varies by database |
| Transactions | Commonly supported | Varies by database |
| Scaling | Often vertical; horizontal options exist | Often designed for distributed scaling |
| Best for | Structured relational data | Specialized access patterns and flexible data |

**Interview takeaway:** NoSQL is not automatically faster or more scalable. Choose based on the data model, access patterns, consistency requirements, and operational needs.

---

## 4. Database Indexing

An index is a data structure that allows the database to find records without scanning every row.

Imagine a table containing 10 million telemetry records.

Without an index, searching for a particular satellite may require examining a large portion of the table.

With an index on `satellite_id`, the database can locate matching records much more efficiently.

### Example

```sql
CREATE INDEX idx_satellite_id
ON Telemetry(satellite_id);
```

Now queries filtering by `satellite_id` can potentially use that index.

### Common index types

- **B-tree:** Common general-purpose index, useful for equality and range queries.
- **Hash:** Useful for equality lookups in databases that support it.
- **Composite:** Index across multiple columns.
- **Unique:** Prevents duplicate indexed values.
- **Full-text:** Supports text searching.

### Composite indexes

An index can cover multiple columns.

```sql
CREATE INDEX idx_satellite_timestamp
ON Telemetry(satellite_id, timestamp);
```

This can help queries such as:

```sql
SELECT *
FROM Telemetry
WHERE satellite_id = 1
ORDER BY timestamp DESC;
```

The order of columns matters. An index on `(satellite_id, timestamp)` is generally most useful when queries filter by the first column or by both columns.

### Index tradeoffs

Indexes improve reads but introduce costs:

- Require additional storage.
- Slow down inserts, updates, and deletes because indexes must be maintained.
- Can become less useful when poorly designed.

**Interview takeaway:** Index columns based on actual query patterns, not simply every column in a table.

---

## 5. Database Transactions and ACID

A transaction is a group of database operations treated as a single logical unit.

For example, sending a command might involve:
1. Creating a command record.
2. Recording its initial status.
3. Updating an associated operational record.

You may want these changes to succeed or fail together.

### ACID properties

ACID describes four important transaction guarantees.

**Atomicity**

All operations in a transaction succeed, or none of them do.

If a transaction fails halfway through, its partial changes are rolled back.

**Consistency**

A transaction moves the database from one valid state to another.

Constraints and rules must remain satisfied.

**Isolation**

Concurrent transactions should not interfere in ways that produce invalid results.

**Durability**

Once a transaction commits, its changes survive failures, subject to the database's durability configuration and guarantees.

### Example

Suppose a command is created and its status is updated.

If the database crashes before the transaction commits, the database should not expose a partially committed transaction.

### Transaction example

```sql
BEGIN;

INSERT INTO Commands (
    command_id,
    satellite_id,
    status
)
VALUES (101, 1, 'PENDING');

INSERT INTO CommandHistory (
    command_id,
    event
)
VALUES (101, 'Command created');

COMMIT;
```

If an operation fails, the application can roll back the transaction.

---

## 6. Isolation Levels and Concurrency

Multiple users or services may access the database simultaneously.

Isolation levels determine what one transaction can observe while another transaction is executing.

### Common concurrency problems

**Dirty read**

A transaction reads data written by another transaction that has not committed.

If the other transaction rolls back, the first transaction has read data that never officially existed.

**Non-repeatable read**

A transaction reads the same row twice and gets different values because another transaction updated it between reads.

**Phantom read**

A transaction repeats a query and sees additional or missing rows because another transaction inserted or deleted matching records.

### Common isolation levels

| Isolation level | General behavior |
|---|---|
| Read Uncommitted | Allows dirty reads |
| Read Committed | Prevents dirty reads |
| Repeatable Read | Prevents dirty and non-repeatable reads; phantom behavior depends on implementation |
| Serializable | Strongest standard isolation; transactions behave as if executed sequentially |

Higher isolation generally provides stronger guarantees but may reduce concurrency or increase contention.

### Optimistic vs. pessimistic locking

**Pessimistic locking**

Assumes conflicts may happen and locks data to prevent conflicting modifications.

Example: Lock a satellite configuration row while updating it.

**Optimistic locking**

Assumes conflicts are uncommon. Transactions proceed, but updates verify that the data has not changed.

Example:

```sql
UPDATE Satellites
SET configuration = 'new_config',
    version = version + 1
WHERE satellite_id = 1
AND version = 5;
```

If zero rows are updated, another operation may have changed the record first.

The application can then reload the data and retry or report a conflict.

---

## 7. Database Scaling

As an application grows, a single database may no longer handle its workload.

There are two primary scaling approaches.

### 7.1 Vertical scaling

Increase the resources available to one database server.

Examples:
- More CPU.
- More RAM.
- Faster storage.
- Higher IOPS.

Advantages:
- Relatively straightforward.
- Minimal architectural changes.

Disadvantages:
- Hardware limits.
- Can become expensive.
- A single server may remain a failure point.

### 7.2 Horizontal scaling

Distribute database workload across multiple machines.

Advantages:
- Can support larger workloads.
- Can improve availability.
- Allows capacity to grow by adding nodes.

Disadvantages:
- More operational complexity.
- Data distribution and consistency become harder.
- Queries across nodes may be more expensive.

### 7.3 Read replicas

A read replica maintains a copy of the primary database.

The primary handles writes, while replicas can serve read requests.

Example:

```text
                 Application
                      |
              Database Router
                /          \
             Writes        Reads
               |             |
           Primary       Read Replica
                             |
                         Read Replica
```

Benefits:
- Distributes read traffic.
- Reduces load on the primary.
- Can improve read availability.

Important limitation: Replication is often asynchronous. A replica may lag behind the primary.

This means a client could write data and immediately read from a replica that has not received the update yet.

This is called **replication lag**.

### 7.4 Sharding

Sharding divides a database into smaller partitions distributed across multiple database servers.

Each shard stores a subset of the data.

Example:

```text
Shard 1: Satellites 1–1000
Shard 2: Satellites 1001–2000
Shard 3: Satellites 2001–3000
```

A shard key determines where a record is stored.

Possible shard keys:
- Satellite ID.
- Customer ID.
- Geographic region.

### Sharding challenges

- Choosing a good shard key.
- Distributing data evenly.
- Handling queries that span multiple shards.
- Rebalancing data as the system grows.
- Maintaining consistency across shards.

A poor shard key can create a **hotspot**, where one shard receives much more traffic than others.

**Interview takeaway:** Read replicas scale reads. Sharding distributes data and workload. They solve different problems.

---

## 8. Database Replication and Consistency

Replication means maintaining copies of data across multiple database nodes.

It can improve availability, read capacity, and disaster recovery.

### Synchronous replication

The primary waits for one or more replicas to acknowledge a write before confirming success.

Advantages:
- Stronger guarantees that acknowledged writes exist on replicas.

Disadvantages:
- Increased write latency.
- Writes can fail or stall if replicas are unavailable.

### Asynchronous replication

The primary confirms the write before replicas necessarily receive it.

Advantages:
- Lower write latency.
- Primary can continue accepting writes when replicas are temporarily behind.

Disadvantages:
- Replicas may contain stale data.
- Recent writes may be lost if the primary fails before replication completes, depending on the system and configuration.

### Strong consistency

After a write completes, subsequent reads return the latest committed value according to the system's consistency guarantees.

### Eventual consistency

Replicas may temporarily disagree, but they are expected to converge if updates stop and replication succeeds.

Example:

A satellite's status changes from `ACTIVE` to `OFFLINE`.

The primary database records the update immediately, but a read replica may temporarily still report `ACTIVE`.

### Read-after-write consistency

A client should see its own completed write when it reads the data afterward.

This can be implemented by:
- Reading from the primary after writing.
- Routing the client's reads to a sufficiently up-to-date replica.
- Using database-specific consistency mechanisms.

**Interview takeaway:** Strong consistency is useful when correctness depends on the latest state. Eventual consistency can be acceptable for dashboards, analytics, and non-critical historical views.

---

## 9. CAP Theorem

The CAP theorem describes a tradeoff in distributed data systems during a network partition.

It states that when a network partition occurs, a distributed system must choose between:

- **Consistency:** Every successful read receives the latest value according to the system's consistency model.
- **Availability:** Every request to a non-failing node receives a response.
- **Partition tolerance:** The system continues operating despite communication failures between nodes.

The important nuance:

**When a partition occurs, a system cannot guarantee both consistency and availability for every request.**

### CP systems

Prioritize consistency during a partition.

Some requests may be rejected or delayed rather than returning potentially stale data.

Useful when correctness is more important than accepting every request.

### AP systems

Prioritize availability during a partition.

Nodes may continue accepting requests, potentially producing conflicting or stale data that must later be reconciled.

Useful when accepting requests is more important than immediately having one globally consistent view.

### Satellite example

Imagine two ground stations temporarily lose connectivity with each other.

Both may have different views of a satellite's status.

For non-critical telemetry dashboards, accepting temporarily stale data may be reasonable.

For a command that could change a satellite's operating configuration, the system may need to prevent conflicting commands.

### Common misconception

CAP does not mean a system permanently chooses only two of the three properties.

The tradeoff is specifically about behavior during a network partition. Without a partition, a system can provide both consistency and availability under appropriate conditions.

---

## 10. Caching

A cache stores frequently accessed data in a faster storage layer to reduce latency and database load.

Example:

Instead of querying the database every time a user requests satellite configuration, the application can retrieve it from Redis.

```text
Application
    |
    v
   Cache
    |
    | Cache miss
    v
 Database
```

### Cache-aside pattern

The application manages the cache.

1. Application checks the cache.
2. If data exists, return it.
3. If data is missing, query the database.
4. Store the result in the cache.
5. Return the result.

### Write-through cache

Writes are sent to the cache and database as part of the write operation.

This helps keep the cache current, depending on implementation.

### Write-behind cache

Writes are initially made to the cache and persisted to the database later.

This can improve write performance but introduces risk if cached data is lost before persistence.

### Cache invalidation

One of the hardest caching problems is determining when cached data becomes stale.

Common strategies:
- Time-to-live (TTL): Expire entries after a defined period.
- Explicit invalidation: Remove or update entries when underlying data changes.
- Versioning: Include a version in the cache key or value.

### Cache challenges

- Stale data.
- Cache misses.
- Cache stampedes.
- Memory limits.
- Cache/database consistency.

A cache stampede occurs when many requests simultaneously miss the cache and overload the database trying to retrieve the same data.

Possible solutions include:
- Request coalescing.
- Locks.
- Randomized expiration times.
- Prewarming frequently used data.

**Interview takeaway:** A cache improves performance but introduces another layer of state that must be managed.

---

## 11. Time-Series Databases

Time-series databases are optimized for data associated with timestamps.

Satellite telemetry is a natural example.

A satellite may continuously produce measurements such as:

- Temperature.
- Battery voltage.
- Power consumption.
- Position.
- Signal strength.
- Sensor readings.

Example:

| timestamp | satellite_id | temperature |
|---|---|---|
| 10:00:00 | SAT-001 | 42.5 |
| 10:00:01 | SAT-001 | 42.6 |
| 10:00:02 | SAT-001 | 42.4 |

### Common time-series capabilities

- Efficient writes of timestamped records.
- Time-based queries.
- Data retention policies.
- Downsampling and aggregation.
- Compression.
- Time-based partitioning.

### Example query

Find the average temperature of a satellite over the last hour:

```sql
SELECT AVG(temperature)
FROM Telemetry
WHERE satellite_id = 'SAT-001'
AND timestamp >= NOW() - INTERVAL '1 hour';
```

### Data retention

Not all telemetry needs to be stored forever.

A system might:
- Keep raw telemetry for 30 days.
- Keep minute-level aggregates for one year.
- Keep daily aggregates for several years.

This reduces storage requirements while preserving useful historical information.

Examples of time-series technologies:
- TimescaleDB.
- InfluxDB.
- Prometheus (primarily for metrics and monitoring).

---

## 12. Data Modeling and Schema Design

Data modeling is the process of deciding how information should be represented and related.

A good schema makes common operations efficient and helps enforce correctness.

### Normalization

Normalization organizes relational data to reduce duplication and update anomalies.

For example, instead of storing the satellite name in every command record, store satellite information in a separate table and reference it using `satellite_id`.

Advantages:
- Less duplicated data.
- Easier updates.
- Better consistency.

Disadvantages:
- More joins.
- Some queries become more complex.

### Denormalization

Denormalization intentionally duplicates or precomputes data to improve read performance.

Example:

A dashboard frequently needs the latest satellite status.

Instead of calculating it from millions of telemetry records every time, maintain a separate table containing the latest known status.

Advantages:
- Faster reads.
- Fewer joins.
- Better support for read-heavy workloads.

Disadvantages:
- More storage.
- Updates become more complicated.
- Duplicated data can become inconsistent.

### Choosing between them

Normalize when correctness and update simplicity are important.

Denormalize when a known read pattern needs better performance and you can manage the additional consistency complexity.

---

## 13. Database Reliability and Recovery

Databases must continue operating through hardware failures, software bugs, and operational mistakes.

### Backups

A backup is a separate copy of data used for recovery.

Common types:

- **Full backup:** Copies the entire database.
- **Incremental backup:** Copies changes since the previous backup.
- **Differential backup:** Copies changes since the last full backup.

Backups should be stored separately from the primary database infrastructure.

### Point-in-time recovery

Allows a database to be restored to a specific point in time.

This often uses:
- A base backup.
- A transaction log or write-ahead log (WAL).

### Write-ahead logging

A database records changes in a log before applying them to the main data files.

If the database crashes, it can use the log to recover committed changes and restore a consistent state.

### Replication vs. backups

Replication is not a replacement for backups.

If an application accidentally deletes records, that deletion may replicate to every replica.

A backup provides a recovery point that may predate the mistake.

### Important reliability metrics

**RPO — Recovery Point Objective**

How much data loss is acceptable, measured in time.

Example: An RPO of five minutes means the recovery process should lose no more than five minutes of data.

**RTO — Recovery Time Objective**

How long the system can remain unavailable before it must be restored.

Example: An RTO of 30 minutes means the service should be restored within 30 minutes.

---

## 14. Choosing the Right Database for a Satellite System

A realistic architecture may use multiple storage technologies.

Different workloads have different requirements.

| Data | Possible storage | Reason |
|---|---|---|
| User accounts | PostgreSQL | Relationships and transactions |
| Satellite configuration | PostgreSQL | Strong consistency and structured data |
| Commands and command history | PostgreSQL | Durable records and transactional updates |
| Latest satellite status | Redis | Fast access to frequently requested state |
| High-volume telemetry | Time-series database | Efficient timestamped writes and queries |
| Large files and images | Object storage | Cost-effective storage of large binary objects |
| Historical analytics | Data warehouse or data lake | Aggregation and long-term analysis |

### Object storage

Object storage stores data as objects inside buckets rather than traditional relational rows.

Useful for:
- Satellite images.
- Logs.
- Large binary files.
- Archived telemetry exports.

Examples:
- Amazon S3.
- Azure Blob Storage.
- Google Cloud Storage.

A relational database can store metadata and references to these objects rather than storing large files directly.

### Example architecture

```text
                 Satellite
                     |
               Ground Station
                     |
                API Gateway
                     |
               Backend Services
                     |
        +------------+-------------+
        |            |             |
     Commands     Telemetry      Users
        |            |             |
    PostgreSQL   Time-Series   PostgreSQL
        |            |
        |          Object Storage
        |
      Redis
   (Cached State)
```

The key idea is to choose storage based on access patterns and guarantees rather than forcing every type of data into one database.

---

## 15. Database Design Considerations for Satellite Communication

Satellite systems introduce constraints that are less common in ordinary web applications.

### Intermittent connectivity

A satellite may not always be connected to a ground station.

The system may need to:
- Buffer telemetry locally.
- Persist commands before transmission.
- Store messages until connectivity returns.
- Track which messages have been delivered.
- Deduplicate messages after reconnection.

### Durable command storage

A command should not exist only in application memory.

A robust system should persist:
- Command ID.
- Target satellite.
- Command payload.
- Creation timestamp.
- Current status.
- Retry count.
- Expiration time.
- Execution result.

This allows the system to recover after a service restart.

### Idempotency

An operation is idempotent if performing it multiple times has the same effect as performing it once.

This matters because communication failures can make it unclear whether a command was successfully delivered.

For example, a ground station sends a command but does not receive an acknowledgment. It may retry the command.

Without protection, the satellite might execute the same operation twice.

An idempotency key can help:

```text
command_id = 12345
```

The receiving system records processed command IDs and ignores duplicates.

However, deduplicating a message does not automatically make every command safe. The command's actual operation must also be designed carefully.

### Eventual synchronization

When a satellite reconnects, the system may need to synchronize:
- New telemetry.
- Command acknowledgments.
- Updated configuration.
- Execution results.
- Locally queued events.

The system must decide how to resolve conflicting updates.

For example, a delayed telemetry update should not overwrite a newer status simply because it arrived later.

Use timestamps, sequence numbers, versions, or other ordering metadata where appropriate.

---

## 16. Common Database Interview Questions

### Fundamentals

1. What is the difference between SQL and NoSQL?
2. What is a primary key?
3. What is a foreign key?
4. What is a database schema?
5. What is database normalization?
6. What is denormalization?
7. What is an index?
8. What are the tradeoffs of indexing?
9. What is a database transaction?
10. Explain the ACID properties.

### Transactions and concurrency

11. What is a dirty read?
12. What is a non-repeatable read?
13. What is a phantom read?
14. What are database isolation levels?
15. What is the difference between optimistic and pessimistic locking?
16. How would you prevent two services from overwriting each other's updates?

### Scaling and distributed databases

17. What is the difference between vertical and horizontal scaling?
18. What is database sharding?
19. What is a shard key?
20. What is a read replica?
21. What is replication lag?
22. What is the difference between synchronous and asynchronous replication?
23. What is strong consistency?
24. What is eventual consistency?
25. Explain the CAP theorem.
26. How would you handle a network partition between database nodes?

### Performance and reliability

27. What is caching?
28. Explain the cache-aside pattern.
29. What is cache invalidation?
30. What is a cache stampede?
31. What is a time-series database?
32. How would you optimize a slow database query?
33. What is write-ahead logging?
34. What is point-in-time recovery?
35. What is the difference between replication and backup?
36. Explain RPO and RTO.

### Practical system questions

37. How would you store satellite telemetry?
38. How would you store commands sent to a satellite?
39. How would you prevent duplicate command execution?
40. How would you handle a satellite that reconnects after being offline for several hours?
41. How would you store large satellite images?
42. How would you support millions of telemetry records per second?
43. How would you keep a dashboard responsive while telemetry is constantly arriving?
44. What happens if a database becomes unavailable while a command is being submitted?

---

## 17. Practical Interview Exercises

### Exercise 1: Design a command database

Design a relational schema for commands sent to satellites.

Consider these entities:

- Satellites.
- Commands.
- Command execution results.
- Command history.

Be prepared to explain:
- Primary and foreign keys.
- How commands are associated with satellites.
- How command status changes are recorded.
- How duplicate commands are prevented.
- How command history is queried.

### Exercise 2: Design telemetry storage

Assume 1,000 satellites each produce 100 telemetry records per second.

That is 100,000 records per second.

Think through:
- Which database would you choose?
- How would you partition the data?
- What indexes would you create?
- How long would you retain raw data?
- How would you query the latest status?
- How would you handle historical analytics?

### Exercise 3: Handle a database failure

A service submits a command to a database, but the database becomes unavailable.

Explain:
- What happens to the request?
- How does the application know whether the transaction committed?
- Should it retry?
- How do you avoid duplicate commands?
- How does the system recover?

### Exercise 4: Handle stale replicas

A user updates a satellite configuration and immediately requests the configuration again.

The read replica has not received the update.

Explain:
- Why does this happen?
- What is replication lag?
- How could you provide read-after-write consistency?
- What tradeoffs do your solutions introduce?

### Exercise 5: Choose the storage technology

For each type of data, choose a storage system and justify your choice:

- User accounts.
- Satellite telemetry.
- Latest satellite status.
- Satellite images.
- Command execution history.
- Historical analytics.

Do not just name a database. Explain the access pattern and guarantees that matter.

---

## 18. Knowledge Checklist

You should be able to explain each of these without relying on memorized definitions.

- [ ] SQL vs. NoSQL
- [ ] Relational database structure
- [ ] Document, key-value, wide-column, and graph databases
- [ ] Primary keys and foreign keys
- [ ] Database indexing and tradeoffs
- [ ] ACID transactions
- [ ] Isolation levels and concurrency problems
- [ ] Optimistic vs. pessimistic locking
- [ ] Vertical vs. horizontal scaling
- [ ] Read replicas and replication lag
- [ ] Database sharding and shard keys
- [ ] Synchronous vs. asynchronous replication
- [ ] Strong vs. eventual consistency
- [ ] CAP theorem
- [ ] Caching and cache invalidation
- [ ] Time-series databases
- [ ] Normalization vs. denormalization
- [ ] Backups and point-in-time recovery
- [ ] Write-ahead logging
- [ ] RPO and RTO
- [ ] Idempotency and duplicate prevention
- [ ] Storage choices for satellite telemetry and commands

---

## 19. Final Takeaway

The most important database concepts for a distributed software system are:

1. **Data modeling:** Understand how to represent information and relationships.
2. **Transactions:** Know how to preserve correctness when multiple operations must succeed together.
3. **Indexing:** Understand how databases make queries efficient and the cost of maintaining indexes.
4. **Scaling:** Know when to use replicas, sharding, and caching.
5. **Consistency:** Understand the tradeoffs between strong and eventual consistency.
6. **Reliability:** Know how to recover from failures using backups, logs, and durable storage.
7. **Workload-driven design:** Choose a database based on how data is written, read, queried, and retained.

For the satellite system interview, pay particular attention to **durable command storage, high-volume telemetry ingestion, idempotency, replication, and intermittent connectivity**.

The interviewer is likely more interested in whether you can explain the tradeoffs behind your choices than whether you can name every database technology.