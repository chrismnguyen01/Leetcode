# Networking & Protocols

## 1. Introduction to Networking

A network allows two or more devices to exchange information.

Examples:
- A browser communicating with a web server.
- Two backend services communicating with each other.
- A ground station communicating with a satellite.
- A server sending telemetry to another server.

When two systems communicate, they need to agree on:
- Where data is being sent.
- How data is formatted.
- How data is transmitted.
- How the receiver interprets the data.
- How errors and failures are handled.

These rules are defined by networking protocols.

### 1.1 What Is a Protocol?

A protocol is a standardized set of rules that determines how two systems communicate.

A protocol can define:
- Message structure.
- Connection establishment.
- Data transmission.
- Error handling.
- Acknowledgments.
- Security.
- Connection termination.

Examples:

| Protocol | Purpose |
|---|---|
| TCP | Reliable, ordered byte-stream transport |
| UDP | Connectionless datagram transport |
| HTTP | Web communication |
| HTTPS | Secure HTTP communication |
| DNS | Domain name resolution |
| TLS | Encryption and authentication |
| WebSocket | Persistent bidirectional communication |
| IP | Routing packets between networks |

---

# 2. The Network Stack

Networking is organized into layers. Each layer has a specific responsibility and interacts with the layers above and below it.

A common model is the TCP/IP model.

## 2.1 TCP/IP Layers

| Layer | Responsibility | Examples |
|---|---|---|
| Application | Defines application-level communication | HTTP, DNS, gRPC |
| Transport | Provides end-to-end transport | TCP, UDP |
| Internet | Routes packets between networks | IP |
| Link | Transfers frames across a local network | Ethernet, Wi-Fi |

### Application Layer

Defines how applications exchange information.

Examples:
- HTTP requests and responses.
- DNS queries.
- gRPC procedure calls.

### Transport Layer

Provides communication between processes running on different machines.

Examples:
- TCP.
- UDP.

The transport layer handles concepts such as ports, reliability, ordering, and segmentation.

### Internet Layer

Responsible for addressing and routing packets between networks.

The primary protocol is IP.

### Link Layer

Handles communication over a local network connection.

Examples:
- Ethernet.
- Wi-Fi.

## 2.2 Encapsulation

When an application sends data, each network layer adds its own information.

Example:

```text
Application Data
       |
       v
TCP Header + Application Data
       |
       v
IP Header + TCP Segment
       |
       v
Ethernet Header + IP Packet
       |
       v
Physical Transmission
```

At the receiving machine, the process is reversed.

Each layer removes its corresponding header and passes the remaining data upward.

This process is called encapsulation and decapsulation.

### Important terminology

| Term | Meaning |
|---|---|
| Frame | Link-layer unit of data |
| Packet | Network-layer unit of data |
| Segment | TCP transport-layer unit of data |
| Datagram | Commonly refers to a UDP unit of data |
| Payload | Actual data being transported |
| Header | Metadata describing the data |

---

# 3. IP Addressing, Ports, and Routing

## 3.1 IP Addresses

An IP address identifies a network interface on an IP network.

There are two major versions.

### IPv4

Uses 32-bit addresses.

Example:

```text
192.168.1.10
```

IPv4 provides approximately 4.3 billion possible addresses.

### IPv6

Uses 128-bit addresses.

Example:

```text
2001:db8::1
```

IPv6 provides a significantly larger address space.

### Public vs. Private IP Addresses

Public IP addresses are globally routable.

Private IP addresses are used inside private networks.

Common private IPv4 ranges:

| Range | Address space |
|---|---|
| 10.0.0.0/8 | 10.x.x.x |
| 172.16.0.0/12 | 172.16.x.x through 172.31.x.x |
| 192.168.0.0/16 | 192.168.x.x |

Private addresses commonly require NAT when communicating with the public internet.

## 3.2 Ports

An IP address identifies a network interface, while a port identifies a particular application endpoint on that machine.

Examples:

| Port | Common Use |
|---|---|
| 22 | SSH |
| 53 | DNS |
| 80 | HTTP |
| 443 | HTTPS |
| 5432 | PostgreSQL |
| 5672 | RabbitMQ |
| 9092 | Kafka |

A network connection is commonly identified by a combination of:

- Source IP.
- Source port.
- Destination IP.
- Destination port.
- Transport protocol.

This is often called a five-tuple when the transport protocol is included.

## 3.3 DNS

DNS stands for Domain Name System.

It translates human-readable domain names into IP addresses.

Example:

```text
User enters:
www.example.com
       |
       v
DNS Resolver
       |
       v
DNS Lookup
       |
       v
IP Address Returned
       |
       v
Browser Connects to Server
```

Without DNS, users would generally need to remember IP addresses instead of domain names.

### DNS concepts

- DNS records.
- A records.
- AAAA records.
- CNAME records.
- MX records.
- DNS caching.
- TTL (time to live).
- Recursive resolvers.
- Authoritative name servers.

### Important question

What happens if a DNS record changes?

DNS caches may continue returning the old address until their cached records expire. This is why DNS changes are not always immediately visible everywhere.

---

# 4. TCP

TCP stands for Transmission Control Protocol.

TCP is a connection-oriented transport protocol that provides a reliable, ordered stream of bytes between two endpoints.

It is commonly used when applications need reliable delivery.

Examples:
- HTTP/1.1.
- HTTP/2.
- gRPC.
- SSH.
- Database connections.

## 4.1 TCP Characteristics

TCP provides:

- Connection establishment.
- Reliable delivery.
- Ordered delivery.
- Error detection.
- Retransmission.
- Flow control.
- Congestion control.

TCP does not provide application-level confirmation that a command was actually processed.

For example, successfully transmitting bytes to a satellite does not necessarily mean the satellite executed the command.

## 4.2 TCP Three-Way Handshake

Before communicating, TCP establishes a connection.

The process uses three messages:

```text
Client                         Server
  |                               |
  |---------- SYN --------------->|
  |                               |
  |<--------- SYN-ACK ------------|
  |                               |
  |---------- ACK --------------->|
  |                               |
  |        Connection Open        |
```

### Step 1: SYN

The client requests a connection.

### Step 2: SYN-ACK

The server acknowledges the request and responds with its own synchronization information.

### Step 3: ACK

The client acknowledges the server.

The connection is now established.

## 4.3 TCP Reliability

TCP uses sequence numbers and acknowledgments to track transmitted data.

Example:

```text
Sender                         Receiver
  |                               |
  |--------- Data --------------->|
  |                               |
  |<-------- ACK -----------------|
  |                               |
  |--------- More Data ---------->|
```

If data is lost, TCP can retransmit it.

The receiving application sees an ordered byte stream, not necessarily the original network packets.

### What happens if a packet is lost?

1. The sender transmits data.
2. The receiver does not successfully receive some data.
3. The sender eventually detects loss through retransmission mechanisms.
4. The missing data is retransmitted.
5. The receiver reconstructs the ordered byte stream.

TCP may use duplicate acknowledgments and retransmission timeouts to detect loss.

## 4.4 Flow Control

Flow control prevents a sender from overwhelming a receiver.

TCP uses a receive window to communicate how much additional data the receiver can accept.

If the receiver cannot process data quickly enough, it can advertise a smaller receive window.

## 4.5 Congestion Control

Congestion control prevents a sender from overwhelming the network.

For example, if a network is experiencing congestion and packet loss, TCP adjusts its transmission rate.

Flow control protects the receiver.

Congestion control protects the network.

## 4.6 TCP Connection Termination

TCP normally uses a four-way handshake to close a connection gracefully.

```text
Client                         Server
  |                               |
  |---------- FIN --------------->|
  |                               |
  |<--------- ACK ----------------|
  |                               |
  |<--------- FIN ----------------|
  |                               |
  |---------- ACK --------------->|
  |                               |
  |        Connection Closed      |
```

## 4.7 TCP Limitations

- Requires connection establishment.
- Has protocol overhead.
- Retransmissions can increase latency.
- Ordered delivery can cause head-of-line blocking.
- A connection can fail during network disruptions.
- Does not guarantee application-level execution.

### What is head-of-line blocking?

Because TCP delivers bytes in order, missing data can prevent later received data from being delivered to the application until the missing bytes are recovered.

This can delay otherwise available data.

---

# 5. UDP

UDP stands for User Datagram Protocol.

Unlike TCP, UDP is connectionless and does not guarantee reliable or ordered delivery.

It sends independent datagrams without establishing a traditional connection.

## 5.1 UDP Characteristics

UDP provides:
- Low protocol overhead.
- No connection handshake.
- Datagram-based communication.
- Port addressing.
- Error detection through checksums.

UDP does not inherently provide:
- Guaranteed delivery.
- Guaranteed ordering.
- Automatic retransmission.
- Flow control.
- Congestion control.

Applications can implement additional reliability mechanisms if required.

## 5.2 TCP vs. UDP

| Category | TCP | UDP |
|---|---|---|
| Connection | Connection-oriented | Connectionless |
| Delivery | Reliable transport | Best effort |
| Ordering | Ordered byte stream | No ordering guarantee |
| Retransmission | Built in | Application-dependent |
| Flow control | Yes | No |
| Congestion control | Yes | No built-in transport mechanism |
| Overhead | Higher | Lower |
| Data model | Byte stream | Datagrams |

## 5.3 When Should You Use UDP?

UDP is useful when:
- Low latency is important.
- Occasional packet loss is acceptable.
- The application can tolerate missing data.
- The application implements its own delivery behavior.
- Datagram boundaries matter.

Examples:
- DNS queries.
- Real-time voice and video.
- Some gaming traffic.
- Certain telemetry systems.

## 5.4 When Should You Use TCP?

TCP is useful when:
- Reliable delivery is important.
- Ordered data is required.
- The application benefits from built-in retransmission.
- You want a stream-based communication model.

Examples:
- Web applications.
- Database communication.
- File transfers.
- gRPC services.

### Satellite example

You might use TCP for reliable communication between backend services and a ground station gateway.

A UDP-based protocol might be appropriate for a latency-sensitive telemetry link, provided the application has suitable loss detection and recovery mechanisms.

The choice depends on the link characteristics and application requirements, not simply on which protocol is faster.

---

# 6. HTTP and HTTPS

HTTP stands for Hypertext Transfer Protocol.

It is an application-layer protocol used for communication between clients and servers.

A browser uses HTTP to request resources from web servers.

Backend services also commonly use HTTP APIs.

## 6.1 HTTP Request/Response Model

```text
Client                         Server
  |                               |
  |---------- Request ----------->|
  |                               |
  |                         Process Request
  |                               |
  |<--------- Response -----------|
  |                               |
```

An HTTP request contains:
- Method.
- URL/path.
- Headers.
- Optional body.

An HTTP response contains:
- Status code.
- Headers.
- Optional body.

## 6.2 Common HTTP Methods

| Method | Purpose |
|---|---|
| GET | Retrieve a resource |
| POST | Submit data or create a resource |
| PUT | Replace a resource |
| PATCH | Partially update a resource |
| DELETE | Delete a resource |

Example:

```http
GET /satellites/123
```

The server might return:

```json id="f2k1vd"
{
  "satellite_id": "123",
  "status": "ONLINE"
}
```

## 6.3 HTTP Status Codes

| Code | Meaning |
|---|---|
| 200 | OK |
| 201 | Created |
| 202 | Accepted for processing |
| 204 | No content |
| 400 | Bad request |
| 401 | Unauthorized / authentication required |
| 403 | Forbidden |
| 404 | Not found |
| 409 | Conflict |
| 429 | Too many requests |
| 500 | Internal server error |
| 502 | Bad gateway |
| 503 | Service unavailable |
| 504 | Gateway timeout |

Important distinction:

`401` means authentication is missing or invalid.

`403` means the caller is authenticated but does not have permission.

`202 Accepted` is particularly useful for asynchronous operations. It indicates that a request has been accepted for processing, not that the operation is complete.

## 6.4 HTTP Is Stateless

HTTP is generally designed around stateless requests.

Each request should contain the information needed to process it, rather than depending on the server remembering the previous request.

Applications can still maintain user sessions through cookies, tokens, and server-side session storage.

## 6.5 HTTP Keep-Alive

HTTP can reuse an existing TCP connection for multiple requests.

This avoids establishing a new TCP connection for every request.

## 6.6 HTTPS

HTTPS is HTTP protected by TLS.

TLS provides:
- Encryption.
- Authentication of the server through certificates.
- Integrity protection.

HTTPS protects data from being read or modified by unauthorized parties while it travels across the network.

---

# 7. TLS and Encryption

TLS stands for Transport Layer Security.

It is used to secure communication between two endpoints.

HTTPS uses TLS to protect HTTP traffic.

## 7.1 What Does TLS Provide?

### Encryption

Prevents unauthorized parties from reading transmitted data.

### Authentication

Allows the client to verify the server's identity using certificates.

### Integrity

Helps ensure transmitted data has not been modified without detection.

## 7.2 Simplified TLS Handshake

```text
Client                         Server
  |                               |
  |-------- ClientHello --------->|
  |                               |
  |<------- ServerHello ----------|
  |<------- Certificate ----------|
  |                               |
  |     Verify Certificate        |
  |                               |
  |<---- Key Establishment ------->|
  |                               |
  |      Secure Connection        |
  |                               |
  |<====== Encrypted Data ========>|
```

The exact handshake depends on the TLS version and configuration.

Modern TLS generally uses asymmetric cryptography for authentication and key establishment, then symmetric encryption for application data.

## 7.3 Important Concepts

- Certificates.
- Certificate authorities.
- Public and private keys.
- Symmetric encryption.
- Asymmetric encryption.
- Key exchange.
- Certificate validation.
- Mutual TLS (mTLS).

### What is mutual TLS?

In normal TLS, the client verifies the server.

With mutual TLS, both the client and server authenticate each other using certificates.

This is useful for service-to-service communication where both endpoints need verified identities.

---

# 8. gRPC

gRPC is a high-performance remote procedure call framework.

It allows one application to call functions exposed by another application over a network.

It commonly uses:
- HTTP/2.
- Protocol Buffers.
- Generated client and server code.

## 8.1 How gRPC Works

Suppose a Command Service needs to communicate with a Communication Service.

Instead of manually constructing HTTP requests, it can call a generated client method.

Example:

```cpp
CommandResponse response;

CommandRequest request;
request.set_satellite_id("123");

stub->SendCommand(&context, request, &response);
```

The generated client serializes the request, sends it over the network, and deserializes the response.

## 8.2 Protocol Buffers

Protocol Buffers (Protobuf) is a serialization format developed by Google.

It converts structured data into a compact binary representation.

Example schema:

```protobuf
syntax = "proto3";

message CommandRequest {
    string satellite_id = 1;
    string command_type = 2;
    bytes payload = 3;
}

message CommandResponse {
    string command_id = 1;
    string status = 2;
}

service SatelliteService {
    rpc SendCommand(CommandRequest)
        returns (CommandResponse);
}
```

This schema can generate client and server code in multiple languages.

## 8.3 gRPC Communication Types

gRPC supports four major communication patterns.

### Unary RPC

One request and one response.

```text
Client ---- Request ----> Server
Client <--- Response ---- Server
```

### Server Streaming

One request, multiple responses.

```text
Client ---- Request ----> Server
Client <--- Response ---- Server
Client <--- Response ---- Server
Client <--- Response ---- Server
```

### Client Streaming

Multiple requests, one response.

```text
Client ---- Request ----> Server
Client ---- Request ----> Server
Client ---- Request ----> Server
Client <--- Response ---- Server
```

### Bidirectional Streaming

Both sides can send multiple messages independently.

```text
Client <==== Messages ====> Server
```

## 8.4 Advantages

- Efficient binary serialization.
- Strongly typed contracts.
- Code generation.
- Supports streaming.
- Works across programming languages.
- HTTP/2 multiplexing.

## 8.5 Disadvantages

- Less browser-friendly than REST.
- Requires Protobuf schemas and generated code.
- Binary messages are less human-readable.
- Requires careful API and schema versioning.

## 8.6 REST vs. gRPC

| Category | REST | gRPC |
|---|---|---|
| Common format | JSON | Protobuf |
| Transport | Usually HTTP/1.1 or HTTP/2 | HTTP/2 in common deployments |
| Readability | High | Lower |
| Performance | Depends on payload and implementation | Often efficient |
| Streaming | Possible, but less standardized | Built-in support |
| Browser support | Excellent | Requires browser-compatible adaptations |
| Code generation | Optional | Common |

### When would you use gRPC?

- Internal service-to-service communication.
- High-throughput applications.
- Strongly typed service contracts.
- Streaming communication.
- Systems with multiple programming languages.

### When would you use REST?

- Public APIs.
- Browser-facing applications.
- Simple resource-based interfaces.
- Integrations where HTTP and JSON compatibility matter.

---

# 9. WebSockets

WebSockets provide persistent, bidirectional communication between a client and server.

Unlike ordinary HTTP request/response communication, either side can send messages at any time after the connection is established.

## 9.1 How WebSockets Work

A WebSocket connection starts with an HTTP upgrade handshake.

After the upgrade, both endpoints communicate over the persistent connection.

```text
Client                         Server
  |                               |
  |------ HTTP Upgrade ---------->|
  |<----- Upgrade Accepted -------|
  |                               |
  |<====== WebSocket Data ========>|
  |<====== WebSocket Data ========>|
  |<====== WebSocket Data ========>|
```

## 9.2 When to Use WebSockets

- Live dashboards.
- Real-time notifications.
- Chat applications.
- Live telemetry updates.
- Applications requiring server-to-client updates without repeated polling.

## 9.3 WebSockets vs. REST

REST:
- Client sends a request.
- Server sends a response.
- Connection may be reused, but the interaction is request/response oriented.

WebSockets:
- Persistent connection.
- Either side can send data.
- Useful for continuous updates.

### Satellite example

A backend might receive telemetry and push live status updates to an operator dashboard through WebSockets.

The WebSocket connection is between the dashboard and backend, not necessarily between the browser and satellite.

---

# 10. Serialization and Data Formats

Serialization converts structured data into a format that can be transmitted or stored.

Deserialization reconstructs the original data structure.

Example:

```text
Application Object
       |
       v
Serialization
       |
       v
Byte Stream
       |
       v
Network Transmission
       |
       v
Deserialization
       |
       v
Application Object
```

## 10.1 JSON

JSON is a human-readable text format.

Example:

```json id="m9m5fg"
{
  "satellite_id": "123",
  "temperature": 22.5,
  "online": true
}
```

Advantages:
- Easy to read.
- Easy to debug.
- Supported by almost every programming language.
- Common in REST APIs.

Disadvantages:
- Larger payloads than many binary formats.
- Parsing can require more processing.
- Schema enforcement is generally less strict unless additional validation is used.

## 10.2 Protocol Buffers

Protobuf is a compact binary serialization format.

Advantages:
- Smaller messages in many use cases.
- Efficient serialization and deserialization.
- Strong schema definitions.
- Code generation.

Disadvantages:
- Not human-readable without decoding tools.
- Requires schema management.
- Schema evolution requires care.

## 10.3 Other Formats

| Format | Characteristics |
|---|---|
| JSON | Human-readable text |
| XML | Structured text, verbose |
| Protocol Buffers | Compact binary, schema-based |
| MessagePack | Compact binary representation |
| Avro | Schema-based serialization, common in data pipelines |
| FlatBuffers | Efficient access to serialized data |

### How to choose?

Consider:
- Payload size.
- Processing overhead.
- Human readability.
- Schema requirements.
- Language compatibility.
- Versioning.
- Whether data must be inspected or debugged easily.

---

# 11. Network Reliability and Failure Handling

Networks are unreliable.

Even if two services are healthy, communication between them can fail.

Possible problems:
- Packet loss.
- High latency.
- Network partitions.
- Connection resets.
- DNS failures.
- Server outages.
- Congestion.
- Timeouts.

## 11.1 Timeouts

A timeout defines how long a component waits for a response before treating the operation as unsuccessful or unknown.

Example:

A Command Service calls another service and waits five seconds.

If no response arrives, the request times out.

Important: A timeout does not prove the operation failed.

The receiving service may have processed the request even though the response was lost.

## 11.2 Retries

A retry attempts an operation again after failure.

Example:

```text
Attempt 1
   |
   v
Request Fails
   |
   v
Wait
   |
   v
Attempt 2
   |
   v
Request Succeeds
```

Retries should be used carefully.

Problems:
- Duplicate operations.
- Increased load during outages.
- Retry storms.
- Delayed completion.

## 11.3 Exponential Backoff

Exponential backoff increases the wait time between retries.

Example:

| Attempt | Delay |
|---|---|
| 1 | 1 second |
| 2 | 2 seconds |
| 3 | 4 seconds |
| 4 | 8 seconds |
| 5 | 16 seconds |

Jitter adds randomness to retry delays to avoid many clients retrying simultaneously.

## 11.4 Connection Pooling

Instead of repeatedly opening and closing connections, applications can reuse established connections.

Advantages:
- Reduces connection setup overhead.
- Reduces resource usage.
- Improves performance.

## 11.5 Keepalive and Heartbeats

Keepalive mechanisms help detect whether a connection or remote endpoint is still responsive.

Heartbeats are periodic messages indicating that a system is alive.

For example, a ground station might periodically report its health to a monitoring service.

---

# 12. Networking Performance

Understanding performance is essential when designing systems that transfer large amounts of data.

## 12.1 Latency

Latency is the time required for data to travel between two endpoints or for an operation to complete.

Common sources:
- Physical distance.
- Network routing.
- Congestion.
- Processing time.
- Protocol overhead.
- Retransmissions.

## 12.2 Bandwidth

Bandwidth is the maximum rate at which a communication link can transfer data.

It is commonly measured in bits per second.

Examples:
- Mbps: megabits per second.
- Gbps: gigabits per second.

## 12.3 Throughput

Throughput is the actual amount of data successfully transferred over a period of time.

A network may have 1 Gbps of bandwidth but achieve lower actual throughput because of congestion, protocol overhead, or endpoint limitations.

## 12.4 Latency vs. Throughput

| Latency | Throughput |
|---|---|
| Time to complete an operation | Amount processed per unit of time |
| Measured in ms or seconds | Measured in requests/sec or bits/sec |
| Important for responsiveness | Important for capacity |

## 12.5 Packet Loss

Packet loss occurs when packets fail to reach their destination.

Possible causes:
- Network congestion.
- Hardware problems.
- Wireless interference.
- Poor signal quality.
- Routing failures.

TCP can retransmit lost data. UDP applications must decide how to handle loss themselves.

## 12.6 MTU

MTU stands for Maximum Transmission Unit.

It is the maximum size of a network-layer packet that can be transmitted over a particular link without fragmentation at that layer.

Incorrect assumptions about MTU can cause performance issues or connectivity problems.

## 12.7 Bandwidth-Delay Product

The bandwidth-delay product estimates how much data can be in transit across a network link.

Formula:

Bandwidth × Round-trip time

For example:

A 100 Mbps connection with a 100 ms round-trip time:

100,000,000 bits/sec × 0.1 sec = 10,000,000 bits

That is approximately 1.25 MB of data in flight.

This concept helps explain why high-latency networks need enough outstanding data to fully utilize available bandwidth.

---

# 13. Satellite Networking Concepts

Satellite communication introduces constraints that are less common in ordinary backend systems.

## 13.1 High Latency

Communication latency depends on distance and the path through the network.

For geostationary satellites, the physical distance can result in significant round-trip delays.

For low Earth orbit satellites, latency is generally lower, but connectivity and coverage can vary as satellites move.

Design implications:
- Avoid unnecessary round trips.
- Use asynchronous communication where appropriate.
- Buffer data locally.
- Avoid assuming every operation can complete immediately.

## 13.2 Intermittent Connectivity

A satellite may only be reachable through a ground station during specific communication windows.

Design implications:
- Commands may need to wait.
- Telemetry may arrive in batches.
- Local storage is important.
- The system must track delivery status.
- Retries need to account for scheduled availability.

## 13.3 Limited Bandwidth

Satellite links may have limited capacity.

Design implications:
- Compress data when beneficial.
- Prioritize critical messages.
- Batch transmissions.
- Avoid sending unnecessary information.
- Monitor queue depth and link utilization.

## 13.4 Store-and-Forward

Store-and-forward communication means data is persisted locally until a suitable communication opportunity becomes available.

Example:

```text
Operator Submits Command
          |
          v
Ground System Stores Command
          |
          v
Satellite Becomes Reachable
          |
          v
Command Is Transmitted
          |
          v
Satellite Acknowledges
```

The system doesn't require continuous connectivity.

## 13.5 Delay-Tolerant Networking (DTN)

DTN is designed for networks with long delays, intermittent connectivity, or frequent disruptions.

It uses a store-and-forward approach.

The Bundle Protocol allows data to be packaged into bundles that can be stored and forwarded across network nodes.

Important concepts:
- Bundles.
- Custody and forwarding concepts.
- Bundle expiration.
- Persistent storage.
- Intermittent links.
- Contact plans.

Relevant standard: RFC 9171, Bundle Protocol Version 7.

---

# 14. Security Considerations for Network Communication

Network communication must be protected from unauthorized access and manipulation.

Important concepts:

### Authentication
Verifies the identity of a communicating endpoint.

### Authorization
Determines what an authenticated endpoint is allowed to do.

### Encryption
Protects data from being read by unauthorized parties.

### Integrity
Detects unauthorized modifications to messages.

### Digital Signatures
Allow a receiver to verify that a message was signed by a holder of a particular private key.

### Replay Protection
Prevents an attacker from reusing an old valid message.

### Mutual TLS
Allows both communicating services to authenticate each other.

### Satellite-specific consideration

A command sent to a satellite should have appropriate authentication, authorization, integrity protection, and replay protection.

Transport encryption alone does not necessarily provide all the application-level guarantees required for command execution.

---

# 15. Common Interview Questions

## Networking Fundamentals

1. What is a network protocol?
2. Explain the TCP/IP network layers.
3. What is encapsulation?
4. What is the difference between a packet and a frame?
5. What is an IP address?
6. What is a port?
7. What is DNS?
8. What happens when a DNS record changes?

## TCP and UDP

9. Explain the TCP three-way handshake.
10. How does TCP guarantee reliable delivery?
11. What happens when a TCP packet is lost?
12. What is TCP flow control?
13. What is congestion control?
14. What is head-of-line blocking?
15. How does TCP terminate a connection?
16. What is the difference between TCP and UDP?
17. When would you use UDP instead of TCP?
18. Does TCP guarantee that an application processed a message?

## Application Protocols

19. What happens during an HTTP request?
20. What is the difference between HTTP and HTTPS?
21. What is the difference between REST and gRPC?
22. What is HTTP/2?
23. What is a WebSocket?
24. When would you use WebSockets?
25. What is TLS?
26. What is mutual TLS?

## Serialization

27. What is serialization?
28. What is the difference between JSON and Protocol Buffers?
29. Why might you choose a binary protocol?
30. How do you handle schema versioning?

## Reliability and Performance

31. What happens when a network connection drops?
32. What is a timeout?
33. Why can retries cause problems?
34. What is exponential backoff?
35. What is connection pooling?
36. What is latency?
37. What is throughput?
38. What is bandwidth?
39. What is packet loss?
40. What is MTU?

## Satellite Communication

41. Why is satellite communication different from traditional networking?
42. How would you handle intermittent connectivity?
43. What is store-and-forward?
44. What is Delay-Tolerant Networking?
45. How would you prioritize messages over a bandwidth-constrained link?
46. How would you communicate with a satellite that is only periodically reachable?

---

# 16. Practical Exercises

## Exercise 1: Explain What Happens When You Visit a Website

Prompt:

"What happens when you type a URL into your browser and press Enter?"

Walk through:

1. Browser parses the URL.
2. Browser checks relevant caches.
3. DNS resolves the hostname.
4. Client establishes a transport connection.
5. TLS handshake occurs for HTTPS.
6. Browser sends an HTTP request.
7. Server processes the request.
8. Server returns an HTTP response.
9. Browser parses and renders the content.

Be prepared to explain DNS, TCP, TLS, HTTP, and caching in greater depth.

## Exercise 2: Choose a Protocol

For each scenario, choose a communication mechanism and explain why.

| Scenario | Your choice |
|---|---|
| Browser retrieving user information | |
| Backend services exchanging commands | |
| Live telemetry dashboard | |
| Large file transfer | |
| Low-latency telemetry over an unreliable link | |
| Service communicating with an intermittently reachable satellite | |

## Exercise 3: Design a Satellite Communication Link

Prompt:

Design the communication layer between a ground station and a satellite.

Consider:
- TCP vs. UDP.
- Message framing.
- Serialization format.
- Authentication.
- Integrity checks.
- Acknowledgments.
- Retransmission.
- Message ordering.
- Data buffering.
- Link failure recovery.

Explain which responsibilities belong to the transport protocol and which must be implemented by the application.

---

# 17. Knowledge Checklist

You should be able to explain these concepts without notes.

### Networking Fundamentals
- [ ] TCP/IP layers.
- [ ] Encapsulation and decapsulation.
- [ ] IP addresses.
- [ ] Ports.
- [ ] DNS.
- [ ] Routing.

### Transport Protocols
- [ ] TCP.
- [ ] TCP three-way handshake.
- [ ] TCP reliability and retransmission.
- [ ] Flow control.
- [ ] Congestion control.
- [ ] UDP.
- [ ] TCP vs. UDP.
- [ ] Head-of-line blocking.

### Application Protocols
- [ ] HTTP and HTTPS.
- [ ] HTTP methods and status codes.
- [ ] REST.
- [ ] gRPC.
- [ ] HTTP/2.
- [ ] WebSockets.
- [ ] TLS and mutual TLS.

### Data Formats
- [ ] Serialization and deserialization.
- [ ] JSON.
- [ ] Protocol Buffers.
- [ ] Binary vs. text formats.
- [ ] Schema versioning.

### Reliability and Performance
- [ ] Timeouts.
- [ ] Retries.
- [ ] Exponential backoff.
- [ ] Connection pooling.
- [ ] Latency.
- [ ] Bandwidth.
- [ ] Throughput.
- [ ] Packet loss.
- [ ] MTU.

### Satellite Networking
- [ ] Intermittent connectivity.
- [ ] Contact windows.
- [ ] Store-and-forward.
- [ ] Delay-Tolerant Networking.
- [ ] Limited bandwidth.
- [ ] Ground station communication.

---

# 18. Final Takeaway

Networking is about understanding how data moves between systems and what guarantees the communication layer provides.

The most important distinction to understand is that **successful network transmission does not necessarily mean successful application processing**.

For example, TCP can reliably deliver a command's bytes to another endpoint, but the receiving application may still reject the command, fail while processing it, or execute it without successfully returning an acknowledgment.

For the satellite communication problem, you should be able to explain:
- How data moves across the network.
- Why you would choose TCP or UDP.
- How application protocols such as HTTP and gRPC work.
- How serialization works.
- How network failures are detected and handled.
- Why satellite communication requires special handling for latency, bandwidth, and intermittent connectivity.