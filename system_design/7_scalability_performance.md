# Scalability & Performance

## 1. What Scalability Means

Scalability is a system's ability to handle increasing workloads while maintaining acceptable performance and reliability.

A system might work perfectly with 100 users but struggle with 100,000 users. A scalable architecture can grow to accommodate that increase without requiring a complete redesign.

Common workload increases include:
- More concurrent users.
- More requests per second.
- Larger datasets.
- More messages or events.
- Higher bandwidth requirements.
- More computationally expensive operations.

Scalability is not simply adding more servers. It requires understanding where the bottlenecks are and choosing the right way to remove them.

### Two important dimensions

**Performance:** How efficiently does the system handle its current workload?

**Scalability:** How well does performance hold up as workload increases?

A system can be fast but not scalable, or scalable but inefficient.

For example, a service might handle 1,000 requests per second with very low latency but become unstable at 2,000 requests per second.

---

## 2. Vertical vs. Horizontal Scaling

There are two fundamental ways to increase system capacity.

### Vertical scaling

Vertical scaling means increasing the resources of an existing machine.

Examples:
- More CPU cores.
- More RAM.
- Faster storage.
- Higher network bandwidth.

<text weight="medium" color="secondary" size="sm">Conceptual example</text>

```text
Before:
+------------------+
|    Server        |
|  4 CPU cores     |
|  16 GB RAM       |
+------------------+

After:
+------------------+
|    Server        |
|  32 CPU cores    |
|  128 GB RAM      |
+------------------+
```

Advantages:
- Relatively simple.
- Often requires fewer architectural changes.
- Can improve performance for workloads that benefit from larger machines.
- Avoids some distributed coordination complexity.

Disadvantages:
- Hardware has physical limits.
- Larger machines can become expensive.
- A single machine remains a potential point of failure.
- Scaling may require downtime or migration.

### Horizontal scaling

Horizontal scaling means adding more machines to distribute the workload.

<text weight="medium" color="secondary" size="sm">Conceptual example</text>

```text
              Load Balancer
                    |
          +---------+---------+
          |         |         |
          v         v         v
       Server 1  Server 2  Server 3
```

Advantages:
- Can scale capacity by adding instances.
- Supports redundancy and fault tolerance.
- Can distribute traffic across multiple machines.
- Often supports incremental growth.

Disadvantages:
- Requires coordination between machines.
- Introduces network communication.
- Shared state becomes more complicated.
- Data consistency and distributed failures must be handled.

### Stateless vs. stateful services

Horizontal scaling is easiest when application servers are stateless.

A stateless service does not rely on local memory or disk to remember information between requests.

For example:

1. Client sends a request to Server 1.
2. Server 1 processes it.
3. The next request can go to Server 2.
4. Both servers retrieve shared state from an external database or cache.

A stateful service maintains information locally.

For example, if a server stores a user's session only in local memory, subsequent requests may need to reach the same server.

Possible solutions:
- Store sessions in Redis or a database.
- Use signed tokens such as JWTs when appropriate.
- Use sticky sessions when necessary.
- Replicate state across instances.

**Interview takeaway:** Stateless application servers generally make horizontal scaling and failover easier.

---

## 3. Load Balancing

A load balancer distributes incoming requests across multiple backend instances.

Its goals include:
- Preventing individual servers from becoming overloaded.
- Improving throughput.
- Increasing availability.
- Distributing traffic efficiently.
- Removing unhealthy instances from service.

<text weight="medium" color="secondary" size="sm">Basic architecture</text>

```text
                 Clients
                    |
                    v
              Load Balancer
                    |
          +---------+---------+
          |         |         |
          v         v         v
       Server A  Server B  Server C
          |         |         |
          +---------+---------+
                    |
                    v
                 Database
```

### Common load-balancing algorithms

**Round robin**

Requests are distributed sequentially.

```text
Request 1 -> Server A
Request 2 -> Server B
Request 3 -> Server C
Request 4 -> Server A
```

Simple, but does not account for differences in server load.

**Weighted round robin**

Servers receive requests according to assigned weights.

For example:
- Server A: weight 3.
- Server B: weight 2.
- Server C: weight 1.

Useful when servers have different capacities.

**Least connections**

Send the next request to the server with the fewest active connections.

Useful when requests have different processing times.

**Least response time**

Prefer servers with lower observed response times, often combined with connection counts.

**IP hash**

Use a hash of the client's IP address to select a backend.

Can provide some session affinity, but may distribute traffic unevenly.

### Health checks

Load balancers should avoid sending traffic to unhealthy instances.

They periodically check whether each backend is healthy.

A backend that fails health checks can be removed from rotation and added back after recovery.

### Layer 4 vs. Layer 7 load balancing

**Layer 4**
- Operates at the transport layer.
- Uses information such as IP addresses and TCP/UDP ports.
- Does not need to understand HTTP request contents.
- Often has lower processing overhead.

**Layer 7**
- Operates at the application layer.
- Understands protocols such as HTTP.
- Can route based on URL paths, headers, cookies, or hostnames.

Example:

```text
/api/users  -> User Service
/api/orders -> Order Service
/api/telemetry -> Telemetry Service
```

### Important consideration

A load balancer can itself become a bottleneck or single point of failure.

Production systems often use redundant load balancers, managed services, or distributed routing infrastructure.

---

## 4. Throughput vs. Latency

These are two of the most important performance concepts.

### Latency

Latency is the time required to complete an operation.

Example:

A request takes 150 milliseconds from the time it is sent until a response is received.

Lower latency generally means a more responsive system.

### Throughput

Throughput measures how much work a system completes per unit of time.

Examples:
- Requests per second.
- Messages per second.
- Megabytes per second.
- Transactions per second.

Higher throughput means the system can process more work.

### They are related but different

Consider two systems:

| Metric | System A | System B |
|---|---:|---:|
| Average latency | 20 ms | 100 ms |
| Throughput | 100 requests/s | 1,000 requests/s |

System A is faster per request, but System B processes more requests per second.

Neither is automatically better. The correct choice depends on requirements.

### Tail latency

Average latency can hide poor performance.

Suppose 99 requests take 20 ms, but one request takes 2 seconds.

The average might still look reasonable, even though one user experiences a very slow response.

Common latency percentiles:

- **p50:** Median latency.
- **p90:** 90% of requests finish within this time.
- **p95:** 95% finish within this time.
- **p99:** 99% finish within this time.
- **p99.9:** 99.9% finish within this time.

For latency-sensitive systems, p95 and p99 are often more useful than averages.

### Little's Law

Little's Law relates concurrency, throughput, and latency:

\[
L = \lambda W
\]

Where:
- \(L\) = average number of requests in the system.
- \(\lambda\) = average arrival rate.
- \(W\) = average time spent in the system.

Example:

If a service processes 100 requests per second and average latency is 200 ms:

\[
L = 100 \times 0.2 = 20
\]

There are approximately 20 requests in the system at a time.

This is useful for reasoning about:
- Worker pool sizes.
- Concurrent connections.
- Queue depth.
- Resource requirements.

---

## 5. Identifying Performance Bottlenecks

A bottleneck is the component limiting the performance of the entire system.

Improving a component that is not the bottleneck may produce little or no overall improvement.

### Common bottlenecks

**CPU-bound**
- Complex calculations.
- Compression.
- Encryption.
- Parsing.
- Image processing.
- Expensive algorithms.

**Memory-bound**
- Large working sets.
- Memory allocation overhead.
- Garbage collection.
- Cache misses.
- Memory bandwidth limitations.

**I/O-bound**
- Database queries.
- Disk reads and writes.
- Network communication.
- File operations.

**Lock contention**
- Multiple threads competing for the same mutex.
- Shared data structures.
- Serialized access to a resource.

**Network-bound**
- Limited bandwidth.
- High round-trip time.
- Packet loss.
- Excessive protocol overhead.

### How to find a bottleneck

Do not guess. Measure.

A practical investigation:

1. Establish a baseline.
2. Measure end-to-end latency and throughput.
3. Break down latency by component.
4. Inspect CPU, memory, disk, and network utilization.
5. Profile the application.
6. Identify the component limiting throughput.
7. Optimize that component.
8. Benchmark again.

### Profiling tools

For C++ applications, useful tools include:
- `perf` for CPU profiling.
- `gprof` for profiling supported builds.
- Valgrind Callgrind for execution profiling.
- AddressSanitizer for memory errors.
- ThreadSanitizer for data races.
- Linux `top`, `htop`, and `iostat` for system-level measurements.

### Amdahl's Law

Amdahl's Law explains the maximum speedup from optimizing only part of a program.

\[
Speedup = \frac{1}{(1-P)+\frac{P}{S}}
\]

Where:
- \(P\) = fraction of execution time improved.
- \(S\) = speedup of that portion.

Example:

Suppose 80% of a program's execution time is spent in a function.

You make that function 4 times faster.

\[
Speedup = \frac{1}{0.2+\frac{0.8}{4}}
\]

\[
Speedup = 2.5
\]

The entire application becomes 2.5 times faster, not 4 times faster.

This demonstrates why profiling matters: optimizing a small portion of the workload has limited impact.

---

## 6. Caching

Caching stores frequently accessed data in a faster location so it can be retrieved without repeatedly accessing the original source.

The goal is to reduce:
- Database load.
- Network communication.
- Computation.
- Response latency.

### Cache hierarchy

A system may use multiple levels of caching:

```text
Client
  |
  v
Browser Cache
  |
  v
CDN Cache
  |
  v
Application Cache
  |
  v
Database
```

Examples:
- Browser cache stores static assets.
- CDN caches content near users.
- Redis stores frequently accessed application data.
- CPU caches store recently used memory.

### Cache-aside pattern

One of the most common caching strategies.

1. Application checks the cache.
2. If the data exists, return it.
3. If not, query the database.
4. Store the result in the cache.
5. Return the result.

```text
        Application
             |
             v
         Check Cache
          /      \
       Hit        Miss
        |           |
        v           v
      Return     Query DB
                    |
                    v
                Update Cache
                    |
                    v
                  Return
```

### Write-through caching

Every write updates both the cache and the database.

Advantages:
- Cache stays relatively current.
- Reads are likely to find updated data.

Disadvantages:
- Writes have additional overhead.
- Both systems must be coordinated.

### Write-behind caching

Writes are first made to the cache and asynchronously persisted to the database.

Advantages:
- Can improve write performance.
- Can batch database operations.

Disadvantages:
- Data may be lost if the cache fails before persistence.
- Requires careful recovery and durability design.

### Cache eviction policies

Caches have limited capacity, so they need eviction policies.

**LRU (Least Recently Used)**

Evicts the item that has not been accessed for the longest time.

**LFU (Least Frequently Used)**

Evicts the item accessed least often.

**FIFO (First In, First Out)**

Evicts the oldest inserted item.

**TTL (Time To Live)**

Expires entries after a specified duration.

### Cache invalidation

One of the hardest caching problems is ensuring cached data does not become stale.

Common approaches:
- TTL expiration.
- Explicit invalidation after writes.
- Versioned cache keys.
- Event-driven invalidation.
- Short-lived caching for rapidly changing data.

### Cache stampede

A cache stampede occurs when a popular cache entry expires and many requests simultaneously query the database to rebuild it.

Possible solutions:
- Request coalescing.
- Distributed locks.
- Randomized TTLs.
- Background refresh.
- Stale-while-revalidate.

### When not to cache

Caching may be inappropriate when:
- Data changes constantly.
- Stale data is dangerous.
- The cache adds more complexity than value.
- Data is rarely reused.
- The source is already sufficiently fast.

For satellite telemetry, the most recent values may be cached for fast dashboard access, but the system should preserve timestamps and clearly distinguish cached values from fresh telemetry.

---

## 7. Concurrency and Parallelism

These concepts are related but not interchangeable.

### Concurrency

Concurrency means multiple tasks make progress during overlapping periods.

Tasks may take turns using a CPU.

For example, a server handles multiple client connections by switching between tasks while waiting for I/O.

### Parallelism

Parallelism means multiple tasks execute at the same time, typically on different CPU cores.

For example, four CPU-intensive tasks execute simultaneously on four cores.

### Comparison

| Concurrency | Parallelism |
|---|---|
| Multiple tasks make progress | Multiple tasks execute simultaneously |
| Can occur on one CPU core | Requires simultaneous execution resources |
| Useful for I/O-heavy workloads | Useful for CPU-heavy workloads |
| Focuses on task coordination | Focuses on simultaneous execution |

### When concurrency helps

Consider a service handling 1,000 network connections.

Most connections spend time waiting for responses from other services.

Concurrency allows the application to handle many connections without dedicating an entire thread to each connection.

Common approaches:
- Thread pools.
- Async I/O.
- Event loops.
- Coroutines.

### When parallelism helps

Consider processing a large telemetry dataset.

The dataset can be divided into independent chunks and processed across multiple CPU cores.

Common approaches:
- Multithreading.
- Multiprocessing.
- SIMD.
- GPU processing.

### Concurrency problems

Adding threads does not automatically improve performance.

Common problems include:

**Race conditions**

Multiple threads access shared state and the result depends on execution order.

**Deadlocks**

Two or more threads wait indefinitely for resources held by each other.

**Lock contention**

Threads spend time waiting for locks instead of doing useful work.

**False sharing**

Different threads modify separate variables that happen to occupy the same CPU cache line, causing unnecessary cache-coherence traffic.

**Oversubscription**

More threads are runnable than the system can efficiently execute, creating scheduling overhead.

### Thread pools

A thread pool maintains a fixed or bounded collection of worker threads.

Instead of creating a new thread for every task:
1. Tasks enter a queue.
2. Available workers take tasks.
3. Workers execute them.
4. Workers return to the pool.

Benefits:
- Reduces thread creation overhead.
- Limits resource usage.
- Makes concurrency easier to manage.

### Choosing a thread pool size

For CPU-bound workloads, a starting point is often close to the number of available CPU cores.

For I/O-bound workloads, more concurrent tasks may be useful because many spend time waiting.

The correct size should be measured rather than assumed.

---

## 8. Rate Limiting

Rate limiting controls how frequently a client or system can make requests.

It protects services from:
- Traffic spikes.
- Abuse.
- Accidental overload.
- Resource exhaustion.
- Unfair resource consumption.

### Common algorithms

**Fixed window**

Allow a maximum number of requests within a fixed time period.

Example:
- 100 requests per minute.
- Counter resets at the beginning of each minute.

Problem: A client may send 100 requests just before the window ends and another 100 immediately after.

**Sliding window**

Tracks requests over a moving time interval.

Provides smoother enforcement than fixed windows.

**Token bucket**

Tokens are added to a bucket at a configured rate.

Each request consumes a token.

If no tokens remain, the request is delayed or rejected.

Example:
- Bucket capacity: 100 tokens.
- Refill rate: 10 tokens per second.
- A client can burst up to 100 requests, then averages 10 requests per second.

**Leaky bucket**

Requests enter a queue and are processed at a steady rate.

This smooths bursts but may introduce waiting time.

### Where rate limiting can happen

- API gateway.
- Load balancer.
- Application service.
- Message broker.
- Database access layer.

### Distributed rate limiting

If an application has multiple instances, each instance maintaining its own counter can allow clients to exceed the global limit.

For example, with four instances each allowing 100 requests per minute, a client might receive 400 requests per minute across the system.

Possible solutions:
- Centralized counters in Redis.
- Atomic operations.
- Distributed token buckets.
- Gateway-level enforcement.

### Rate limiting vs. load shedding

Rate limiting restricts how much work a client is allowed to submit.

Load shedding rejects work because the system is under pressure.

They solve related but different problems.

---

## 9. Backpressure

Backpressure prevents a fast producer from overwhelming a slower consumer.

Consider a telemetry pipeline:

```text
Satellite
    |
    v
Ingestion Service
    |
    v
Message Queue
    |
    v
Processing Workers
    |
    v
Database
```

Suppose ingestion receives 10,000 messages per second, but workers can process only 6,000.

The queue grows by approximately 4,000 messages per second.

Eventually, the queue may consume all available storage or memory.

### Backpressure strategies

**Bounded queues**

Limit how many messages can be buffered.

**Producer throttling**

Slow down producers when consumers fall behind.

**Demand-based consumption**

Consumers request more work only when they have capacity.

**Batching**

Process multiple messages together to reduce overhead.

**Load shedding**

Drop or reject lower-priority work when capacity is exhausted.

**Horizontal scaling**

Add consumers when processing can be distributed safely.

### Backpressure vs. buffering

Buffering absorbs temporary differences between producer and consumer speeds.

Backpressure controls the system when that difference persists.

A buffer cannot solve a sustained capacity problem.

If incoming work consistently exceeds processing capacity, the system must:
- Increase processing capacity.
- Reduce incoming work.
- Discard or defer work.
- Change the processing requirements.

---

## 10. Batching and Vectorization

Performance can often be improved by processing multiple items together.

### Batching

Instead of making one operation per item, group multiple items into a single operation.

Example:

Without batching:
- 1,000 database inserts.
- 1,000 network requests.
- 1,000 individual message publications.

With batching:
- One database batch insert.
- A small number of network requests.
- Grouped message publication.

Benefits:
- Reduces per-operation overhead.
- Reduces network round trips.
- Improves throughput.

Tradeoffs:
- Adds latency while waiting for a batch to fill.
- Requires memory to hold the batch.
- Can make failures more complicated.
- May create uneven processing times.

### Vectorization and SIMD

SIMD stands for Single Instruction, Multiple Data.

It allows one CPU instruction to operate on multiple data elements simultaneously.

Example:

Instead of adding two numbers at a time:

```text
A[0] + B[0]
A[1] + B[1]
A[2] + B[2]
A[3] + B[3]
```

A SIMD instruction may process multiple elements in one operation.

Useful for:
- Image processing.
- Signal processing.
- Filtering.
- Compression.
- Numerical computation.

Vectorization is especially useful when the same operation is applied to large collections of data.

---

## 11. Database Performance and Scaling

Databases are frequently the limiting factor in application performance.

### Indexing

An index allows the database to locate records without scanning every row.

Without an index, a query may require a full table scan.

With an appropriate index, the database can locate matching rows much faster.

Tradeoffs:
- Indexes consume storage.
- Inserts and updates become more expensive.
- Too many indexes can hurt write performance.

### Query optimization

Common techniques:
- Select only required columns.
- Avoid unnecessary joins.
- Use indexes appropriately.
- Inspect query execution plans.
- Avoid N+1 queries.
- Paginate large result sets.
- Use batch operations when appropriate.

### Read replicas

A primary database handles writes while one or more replicas serve reads.

```text
          Application
               |
        +------+------+
        |             |
        v             v
      Writes        Reads
        |             |
        v             v
     Primary       Replica
        |             ^
        +-------------+
          Replication
```

Advantages:
- Offloads read traffic.
- Can improve read scalability.
- Provides additional copies of data.

Tradeoffs:
- Replication lag.
- Stale reads.
- More operational complexity.
- Failover and consistency considerations.

### Sharding

Sharding divides a dataset across multiple database instances.

Example:

```text
Users 0-999,999       -> Database A
Users 1,000,000-1,999,999 -> Database B
Users 2,000,000-2,999,999 -> Database C
```

A shard key determines where each record is stored.

Good shard keys distribute data and traffic relatively evenly.

Poor shard keys can create hotspots.

### Connection pooling

Opening database connections is expensive.

A connection pool maintains reusable connections.

Benefits:
- Reduces connection establishment overhead.
- Limits concurrent database connections.
- Improves resource management.

However, an oversized connection pool can overload the database.

### N+1 query problem

An application retrieves a list of 100 records, then issues one additional query for each record.

That produces 101 queries instead of one or a small number of queries.

Solutions:
- Joins.
- Eager loading.
- Batch queries.
- Data loaders.

---

## 12. Network and Data Transfer Performance

Network communication can dominate end-to-end latency, especially in distributed systems.

### Round-trip time

Round-trip time (RTT) is the time for a message to travel to a destination and for a response to return.

High RTT makes repeated request-response operations expensive.

For satellite communication, RTT may be substantially higher than typical terrestrial networking.

### Reduce round trips

Possible approaches:
- Batch requests.
- Combine related operations.
- Use asynchronous communication.
- Pipeline operations.
- Cache frequently accessed data.
- Avoid chatty service-to-service interactions.

### Compression

Compression reduces the amount of data transferred.

Advantages:
- Lower bandwidth consumption.
- Faster transfer over bandwidth-limited links.
- Reduced storage requirements.

Disadvantages:
- CPU overhead.
- Additional latency for small payloads.
- Compression may be ineffective for already compressed data.

### Serialization

Serialization converts structured data into a format suitable for storage or transmission.

Common formats:
- JSON.
- Protocol Buffers.
- MessagePack.
- Avro.

Binary formats such as Protocol Buffers can reduce payload size and parsing overhead compared with verbose text formats, depending on the data and implementation.

### Data locality

Moving computation closer to the data can be more efficient than transferring large datasets across a network.

For example:
- Filter telemetry near the ingestion point.
- Aggregate data before transmitting it.
- Process data in the same region as its storage.
- Avoid repeatedly transferring the same large dataset.

For satellite systems, onboard filtering or aggregation may reduce the amount of telemetry that must be transmitted over constrained links.

---

## 13. Applying Scalability to a Satellite Communication System

Imagine a system that receives telemetry from hundreds of satellites and supports command operations from multiple ground control users.

### Initial architecture

```text
Users
  |
  v
API Gateway
  |
  v
Application Server
  |
  +------> Database
  |
  +------> Satellite Gateway
```

This might work for a small deployment.

As the system grows, several bottlenecks emerge.

### Problem 1: Too many incoming requests

Solution:
- Add multiple stateless application instances.
- Put a load balancer in front.
- Scale horizontally based on traffic and resource utilization.

### Problem 2: Database becomes overloaded

Solution:
- Add appropriate indexes.
- Optimize queries.
- Introduce caching.
- Add read replicas.
- Consider partitioning or sharding when necessary.

### Problem 3: Telemetry arrives faster than it can be processed

Solution:
- Buffer incoming telemetry in a durable message queue.
- Scale consumers horizontally.
- Batch database writes.
- Apply backpressure.
- Prioritize critical telemetry.

### Problem 4: Satellite links have limited bandwidth

Solution:
- Compress telemetry.
- Batch messages.
- Filter unnecessary data.
- Aggregate data before transmission.
- Prioritize important commands and telemetry.

### Problem 5: One satellite generates significantly more traffic

Solution:
- Partition processing by satellite ID or another appropriate key.
- Apply per-satellite rate limits.
- Monitor hot partitions.
- Prevent one satellite from exhausting shared resources.

### Problem 6: Command latency becomes too high

Solution:
- Measure latency across the entire command path.
- Identify whether the bottleneck is the API, database, queue, ground station, or communication link.
- Remove unnecessary synchronous dependencies.
- Prioritize critical commands.
- Avoid unnecessary database and network round trips.

### Example scalable architecture

```text
                 Ground Control Users
                          |
                          v
                     Load Balancer
                          |
              +-----------+-----------+
              |           |           |
              v           v           v
           API 1        API 2        API 3
              |           |           |
              +-----------+-----------+
                          |
                 +--------+--------+
                 |                 |
                 v                 v
           Command Queue     Telemetry Queue
                 |                 |
                 v                 v
          Command Workers    Telemetry Workers
                 |                 |
                 v                 v
          Satellite Gateway   Telemetry Storage
                 |                 |
                 v                 v
             Satellites       Read Replicas
                                   |
                                   v
                               Dashboards

           Shared Cache / Monitoring / Metrics
```

The architecture separates workloads so command processing and telemetry ingestion can scale independently.

This is important because they have different performance characteristics:
- Commands may require strict ordering and careful execution tracking.
- Telemetry ingestion may require high throughput and batching.
- Dashboards may generate large volumes of read traffic.

---

## 14. Interview Questions You Should Be Able to Answer

### Scaling fundamentals

1. What is the difference between vertical and horizontal scaling?
2. Why are stateless services easier to scale?
3. What is a load balancer?
4. What is the difference between Layer 4 and Layer 7 load balancing?
5. What is a single point of failure?
6. How would you scale a service from 100 to 100,000 requests per second?

### Performance

7. What is the difference between throughput and latency?
8. What is tail latency?
9. What do p50, p95, and p99 mean?
10. How would you identify a performance bottleneck?
11. What is Amdahl's Law?
12. How does Little's Law relate concurrency, throughput, and latency?

### Caching and databases

13. What is cache-aside?
14. What is the difference between write-through and write-behind caching?
15. What is a cache stampede?
16. How does an index improve database performance?
17. What is a read replica?
18. What is database sharding?
19. What is the N+1 query problem?

### Concurrency and capacity

20. What is the difference between concurrency and parallelism?
21. When would you use a thread pool?
22. Why can adding more threads make performance worse?
23. What is lock contention?
24. What is false sharing?
25. How would you choose a thread pool size?

### Traffic management

26. What is rate limiting?
27. Explain the token bucket algorithm.
28. What is backpressure?
29. What is load shedding?
30. How would you prevent one client from overwhelming a service?

### Distributed performance

31. How does batching improve throughput?
32. What is the tradeoff between batching and latency?
33. How can network round trips affect performance?
34. How would you scale a telemetry ingestion pipeline?
35. How would you prevent one satellite from becoming a hot partition?

---

## 15. Practice Exercises

### Exercise 1: Scaling an API

You have a service running on one server. It currently handles 500 requests per second, but traffic is expected to grow to 20,000 requests per second.

Explain how you would scale it.

A strong answer should consider:
- Load balancing.
- Stateless application instances.
- Horizontal scaling.
- Database capacity.
- Caching.
- Rate limiting.
- Monitoring and autoscaling.
- Load testing.

### Exercise 2: High latency

Your service handles 5,000 requests per second, but p99 latency has increased from 100 ms to 2 seconds.

How would you investigate?

Consider:
- Distributed tracing.
- Database query latency.
- Queue depth.
- CPU and memory.
- Lock contention.
- Network latency.
- Downstream dependencies.
- Tail latency at each component.

### Exercise 3: Telemetry throughput

A satellite sends 50,000 telemetry messages per second. Your processing service can handle only 30,000 messages per second.

What would you do?

Consider:
- Durable buffering.
- Horizontal consumer scaling.
- Batching.
- Partitioning.
- Backpressure.
- Filtering.
- Prioritization.
- Storage write performance.

### Exercise 4: Database bottleneck

Your application servers are using only 20% CPU, but overall request latency is high. Database CPU is consistently at 95%.

How would you improve performance?

Consider:
- Query plans.
- Indexes.
- Connection pooling.
- Caching.
- Read replicas.
- Batch operations.
- Query reduction.
- Sharding if necessary.

### Exercise 5: Multithreaded processing

You have a CPU-intensive processing task that handles four million filters.

How would you improve performance?

Consider:
- Profiling first.
- Parallelizing independent work.
- Choosing an appropriate thread count.
- Minimizing shared state.
- Reducing lock contention.
- Improving memory locality.
- Batching.
- SIMD or vectorization.
- Measuring throughput and tail latency.

### Exercise 6: Hot partition

A telemetry system partitions messages by satellite ID. One satellite generates 60% of all traffic.

What problems might occur, and how would you address them?

Consider:
- Uneven partition load.
- Consumer hotspots.
- Partition key design.
- Subpartitioning.
- Dedicated processing capacity.
- Per-satellite quotas.
- Preserving ordering where required.

---

## 16. How to Structure a Scalability Interview Answer

When asked how you would scale a system, use this sequence.

**1. Establish the workload**

Ask:
- How many users?
- How many requests per second?
- What is the expected data volume?
- What are the latency requirements?
- Is the workload read-heavy or write-heavy?
- Are there bursty traffic patterns?

**2. Identify the bottleneck**

Determine whether the limitation is:
- CPU.
- Memory.
- Database.
- Disk.
- Network.
- Lock contention.
- External dependencies.

**3. Choose the scaling strategy**

Explain whether vertical or horizontal scaling is appropriate.

For horizontal scaling, discuss load balancing and stateless application instances.

**4. Optimize the data path**

Consider:
- Caching.
- Indexing.
- Query optimization.
- Batching.
- Compression.
- Data locality.

**5. Control workload**

Discuss:
- Rate limiting.
- Backpressure.
- Queue limits.
- Load shedding.
- Priority handling.

**6. Measure the result**

Use:
- Throughput.
- p50/p95/p99 latency.
- Error rate.
- Resource utilization.
- Queue depth.
- Cost per request.

Do not claim that a design scales simply because it uses multiple servers. Explain why the architecture can handle increased workload and what its next bottleneck might be.

---

## 17. Key Takeaways

- Vertical scaling increases the resources of one machine.
- Horizontal scaling adds more machines.
- Stateless services are generally easier to scale horizontally.
- Load balancers distribute incoming requests.
- Throughput measures work completed per unit of time.
- Latency measures how long an operation takes.
- Tail latency reveals slow requests that averages can hide.
- Profiling helps identify actual bottlenecks.
- Caching reduces repeated computation and data access.
- Concurrency allows multiple tasks to make progress; parallelism executes tasks simultaneously.
- Rate limiting protects services from excessive traffic.
- Backpressure prevents producers from overwhelming consumers.
- Batching reduces per-operation overhead.
- Database indexes, replicas, and sharding address different scaling problems.
- Network round trips can dominate performance in distributed systems.
- Optimization should be driven by measurement, not assumptions.

**The central interview principle: Understand the workload, measure the bottleneck, and scale the component that limits the system. Every optimization has tradeoffs, so explain what it improves, what it costs, and where the next bottleneck may appear.**