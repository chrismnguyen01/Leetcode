# Core Software Knowledge Interview – Study Guide

**Target:** Anduril Industries – Core Software Knowledge Interview  
**Primary topic:** What happens when you type a URL into a browser and press Enter?  
**Purpose:** Understand the complete lifecycle of a web request, from user input to browser rendering, including the underlying networking, operating system, security, and distributed systems concepts.

---

# Table of Contents

1. [How to Approach the Interview](#1-how-to-approach-the-interview)
2. [The Big Picture](#2-the-big-picture)
3. [URL Parsing and Browser Processing](#3-url-parsing-and-browser-processing)
4. [DNS Resolution](#4-dns-resolution)
5. [Networking Fundamentals](#5-networking-fundamentals)
6. [Establishing a Connection – TCP](#6-establishing-a-connection--tcp)
7. [UDP and QUIC](#7-udp-and-quic)
8. [TLS and HTTPS](#8-tls-and-https)
9. [HTTP Protocol](#9-http-protocol)
10. [Sending and Receiving Network Data](#10-sending-and-receiving-network-data)
11. [Server-Side Processing](#11-server-side-processing)
12. [Distributed Systems](#12-distributed-systems)
13. [HTTP Response](#13-http-response)
14. [Browser Rendering](#14-browser-rendering)
15. [Operating Systems Fundamentals](#15-operating-systems-fundamentals)
16. [Concurrency and Multithreading](#16-concurrency-and-multithreading)
17. [Performance and Reliability](#17-performance-and-reliability)
18. [Failure Scenarios and Troubleshooting](#18-failure-scenarios-and-troubleshooting)
19. [Advanced Networking Topics](#19-advanced-networking-topics)
20. [Interview Question Bank](#20-interview-question-bank)
21. [Mock Interview Notes](#21-mock-interview-notes)
22. [Additional Study Resources](#22-additional-study-resources)

---

# 1. How to Approach the Interview

## Interview Format

The interview is expected to be conversational and educational in nature.

The interviewer provides a broad question, and I am expected to explain the underlying concepts as if I were teaching a lesson.

The interviewer may interrupt at any point to ask for:
- More technical detail.
- Clarification of a concept.
- Why a particular component is necessary.
- How two technologies differ.
- What happens when something fails.
- How a particular mechanism works internally.

The goal is to demonstrate fundamental software engineering knowledge and the ability to reason about complex systems.

## Recommended Explanation Strategy

Use the following approach when explaining a concept:

1. **What:** Explain what the technology or component does.
2. **Why:** Explain why it exists and what problem it solves.
3. **How:** Explain how it works internally.
4. **Tradeoffs:** Discuss alternatives and their advantages/disadvantages.
5. **Failure:** Explain what happens when it doesn't work.

For example:

**Question:** What is DNS?

- What: DNS translates human-readable domain names into IP addresses.
- Why: Computers need IP addresses to communicate across IP networks.
- How: A recursive resolver obtains the requested record, potentially querying root, TLD, and authoritative nameservers.
- Tradeoffs: DNS caching reduces latency and lookup traffic, but cached records can remain available until their TTL expires.
- Failure: If resolution fails, the browser generally cannot establish a connection using that hostname.

## General Interview Advice

- Start with a high-level explanation.
- Avoid jumping into implementation details before establishing context.
- Explain terminology when introducing it.
- Don't memorize a script.
- Be prepared to draw diagrams.
- Relate concepts to real-world systems.
- Think out loud when reasoning through unfamiliar questions.
- Don't bluff when you don't know something.

---

# 2. The Big Picture

## The Question

"What happens when you type https://www.google.com into your browser and press Enter?"

The process can be divided into eight major stages.

1. Browser processing and URL parsing.
2. DNS resolution.
3. Establishing a network connection.
4. TLS handshake and encryption.
5. Sending an HTTP request.
6. Server-side request processing.
7. Receiving an HTTP response.
8. Browser rendering.

## High-Level Flow

```text
User enters URL
      |
      v
Browser parses URL
      |
      v
DNS resolution
      |
      v
Obtain destination IP
      |
      v
Establish transport connection
      |
      v
TLS handshake (HTTPS)
      |
      v
Send HTTP request
      |
      v
Network infrastructure
      |
      v
Server processes request
      |
      v
HTTP response returned
      |
      v
Browser parses HTML/CSS/JS
      |
      v
DOM + CSSOM + Render Tree
      |
      v
Layout -> Paint -> Composite
      |
      v
Website displayed
```

**Important:** This is a simplified flow. Real browsers perform optimizations such as caching, connection reuse, speculative loading, and parallel resource fetching.

HTTP/3 also changes the connection establishment process by using QUIC over UDP instead of TCP.

## Concepts to Understand

- Application layer
- Transport layer
- Network layer
- Link layer
- DNS
- TCP
- UDP
- TLS
- HTTP
- IP routing
- Browser rendering

---

# 3. URL Parsing and Browser Processing

## Overview

Before communicating with a server, the browser must interpret the input provided by the user.

It determines whether the input is a URL or a search query and parses the URL into its individual components.

## Anatomy of a URL

Example:

```text
https://www.example.com:443/products?id=123#reviews
```

| Component | Value | Description |
|---|---|---|
| Scheme | https | Protocol used |
| Hostname | www.example.com | Destination hostname |
| Port | 443 | Destination port |
| Path | /products | Requested resource |
| Query | id=123 | Additional parameters |
| Fragment | reviews | Location within the resource |

## Browser Responsibilities

The browser may:

1. Parse the URL.
2. Normalize the URL.
3. Determine the destination origin.
4. Check relevant caches.
5. Check for an existing reusable connection.
6. Begin DNS resolution if necessary.
7. Initiate the network request.

## Caching

Browsers can cache multiple types of information:

- DNS records.
- HTTP responses.
- Images and other static resources.
- JavaScript and CSS.
- TLS session information.
- Existing network connections.

Caching reduces network latency and avoids unnecessary work.

### Questions to Understand

- What is a URL?
- What is the difference between a URL and URI?
- What is an origin?
- What is a browser cache?
- What is DNS caching?
- What happens when a browser already has an open connection?
- What is connection pooling?
- What is a cache hit versus a cache miss?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 4. DNS Resolution

## Overview

DNS stands for Domain Name System.

DNS translates human-readable domain names into IP addresses.

For example:

```text
www.google.com -> 142.250.x.x
```

Computers use IP addresses to identify destinations on IP networks. DNS provides a naming system that makes those destinations easier for humans to access.

## DNS Resolution Process

When the browser needs to resolve a hostname:

1. Check the browser's DNS cache.
2. Check the operating system's DNS cache.
3. Check other configured local name-resolution mechanisms, such as the hosts file.
4. If necessary, send a query to a recursive DNS resolver.
5. The recursive resolver checks its cache.
6. If it doesn't have the answer, it may query the DNS hierarchy.
7. The resolver returns the requested DNS record.
8. The result is cached according to its TTL.

## DNS Hierarchy

DNS uses a hierarchical structure.

```text
                Root DNS Server
                       |
                       v
                .com TLD Server
                       |
                       v
          Authoritative DNS Server
                       |
                       v
             www.example.com
                       |
                       v
                 IP Address
```

### 1. Root Nameservers

Root nameservers direct resolvers toward the appropriate Top-Level Domain nameservers.

They don't generally contain the final IP address for the requested website.

### 2. TLD Nameservers

TLD stands for Top-Level Domain.

Examples:

- .com
- .org
- .net
- .gov

A TLD nameserver directs the resolver toward the authoritative nameservers for a domain.

### 3. Authoritative Nameservers

Authoritative nameservers contain the actual DNS records for a domain.

They provide the requested information, such as an A or AAAA record.

## DNS Record Types

| Record | Purpose |
|---|---|
| A | Maps hostname to IPv4 address |
| AAAA | Maps hostname to IPv6 address |
| CNAME | Alias pointing to another hostname |
| MX | Mail exchange server |
| NS | Nameserver for a domain |
| TXT | Text-based DNS information |
| PTR | Reverse DNS lookup |
| SOA | Start of Authority information |

## Recursive vs. Authoritative DNS

**Recursive resolver:**
- Accepts queries from clients.
- Finds the requested DNS information.
- May query other DNS servers.
- Caches responses.

**Authoritative nameserver:**
- Holds authoritative DNS records for a domain.
- Provides answers based on its configured zone data.

## DNS Transport

Traditional DNS commonly uses:

- UDP port 53 for ordinary queries.
- TCP port 53 when TCP is required, including certain large responses and zone transfers.

Other options include:

- DNS over HTTPS (DoH).
- DNS over TLS (DoT).

## DNS Caching and TTL

TTL stands for Time To Live.

It determines how long a DNS record may be cached.

A longer TTL:
- Reduces DNS query frequency.
- Can improve lookup performance.
- Means changes may take longer to be reflected by caches.

A shorter TTL:
- Allows cached records to expire sooner.
- Increases the frequency of DNS queries.

## Potential Failure Scenarios

- DNS server unavailable.
- NXDOMAIN response.
- DNS timeout.
- Incorrect DNS records.
- Expired or stale cached information.

## Questions to Understand

- Why do we need DNS?
- What is recursive DNS?
- What is authoritative DNS?
- What happens when you enter a domain for the first time?
- What is an A record?
- What is an AAAA record?
- What is a CNAME?
- What is TTL?
- Why does DNS use UDP?
- Can DNS use TCP?
- What happens if DNS resolution fails?
- What is DNS poisoning?
- What is DNS spoofing?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 5. Networking Fundamentals

## Overview

Networking allows computers and other devices to communicate with one another.

When a browser accesses a website, data must travel from the local machine across one or more networks to reach the destination server.

Understanding networking requires understanding how data is addressed, packaged, transmitted, routed, and received.

## Network Protocol Layers

A useful conceptual model is the OSI model.

| Layer | Name | Responsibility |
|---|---|---|
| 7 | Application | Application-level protocols |
| 6 | Presentation | Data representation and transformation |
| 5 | Session | Session management |
| 4 | Transport | End-to-end data delivery |
| 3 | Network | Logical addressing and routing |
| 2 | Data Link | Local network communication |
| 1 | Physical | Physical transmission of bits |

The TCP/IP model is another commonly used model.

| TCP/IP Layer | Examples |
|---|---|
| Application | HTTP, DNS, TLS, SSH |
| Transport | TCP, UDP |
| Internet | IPv4, IPv6, ICMP |
| Link | Ethernet, Wi-Fi |

These models are conceptual. Real protocol implementations don't always fit neatly into one layer.

## Encapsulation

When data travels through a network, each layer adds its own protocol information.

For example, an HTTP request may be encapsulated like this:

```text
Application:
    HTTP Data

Transport:
    TCP Header + HTTP Data

Network:
    IP Header + TCP Segment

Data Link:
    Ethernet Header + IP Packet + Ethernet Trailer

Physical:
    Bits transmitted over the medium
```

At the receiving machine, the process is reversed. Each layer processes and removes its corresponding header.

## Important Networking Terminology

### IP Address

A logical address used to identify an interface on an IP network.

There are two major versions:

- IPv4: 32-bit addresses.
- IPv6: 128-bit addresses.

### MAC Address

A link-layer address associated with a network interface.

Ethernet and Wi-Fi use link-layer addressing to communicate on local networks.

### Port

A logical identifier used by transport protocols to direct traffic to the appropriate application endpoint.

Examples:

- HTTP: 80
- HTTPS: 443
- DNS: 53
- SSH: 22

### Socket

An operating system abstraction used by applications to communicate over a network.

A TCP connection is commonly identified by a combination of:

- Source IP.
- Source port.
- Destination IP.
- Destination port.
- Transport protocol.

### Packet

A general term for a unit of transmitted network data.

More specifically:
- TCP data is carried in TCP segments.
- IP carries packets.
- Ethernet carries frames.

## IP Routing

IP routing determines how packets travel from their source network to their destination network.

Routers inspect destination IP addresses and use routing tables to determine where packets should be forwarded.

A packet may travel through multiple routers before reaching its destination.

## Private vs. Public IP Addresses

Private IPv4 address ranges include:

- 10.0.0.0/8
- 172.16.0.0/12
- 192.168.0.0/16

Private IP addresses are not directly globally routable.

NAT (Network Address Translation) allows devices using private addresses to communicate through a public-facing address.

## Questions to Understand

- What is an IP address?
- What is a MAC address?
- What is the difference between IPv4 and IPv6?
- What is a router?
- What is a switch?
- What is a gateway?
- What is a subnet?
- What is a subnet mask?
- What is CIDR?
- What is NAT?
- What is ARP?
- What is the difference between a packet, segment, and frame?
- What is encapsulation?
- What happens when a packet travels across multiple networks?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 6. Establishing a Connection – TCP

## Overview

TCP stands for Transmission Control Protocol.

TCP is a connection-oriented transport-layer protocol that provides reliable, ordered delivery of a byte stream.

When using HTTPS over HTTP/1.1 or HTTP/2, the browser commonly establishes a TCP connection before performing the TLS handshake.

## TCP Characteristics

TCP provides:

- Reliable delivery.
- Ordered delivery.
- Error detection.
- Retransmission.
- Flow control.
- Congestion control.
- Full-duplex communication.
- Connection-oriented communication.

TCP does not guarantee that an application will receive a response within a particular amount of time.

## TCP Three-Way Handshake

Before sending application data, TCP establishes a connection.

The three-way handshake synchronizes the initial sequence numbers and establishes the connection state on both endpoints.

```text
Client                         Server
  |                               |
  | -------- SYN ---------------> |
  |                               |
  | <------ SYN-ACK ------------- |
  |                               |
  | -------- ACK ---------------> |
  |                               |
  |       Connection Established  |
```

### Step 1: SYN

The client sends a SYN packet to request a connection.

It includes an initial sequence number.

### Step 2: SYN-ACK

The server acknowledges the client's SYN and sends its own SYN.

It includes:
- Its own initial sequence number.
- An acknowledgment of the client's sequence number.

### Step 3: ACK

The client acknowledges the server's SYN.

Both endpoints can now exchange application data.

## TCP Sequence Numbers

TCP treats data as a continuous byte stream.

Sequence numbers identify the position of bytes within that stream.

They allow the receiver to:
- Determine which bytes have arrived.
- Identify missing data.
- Reassemble data in order.
- Detect duplicate segments.

## Acknowledgments

TCP uses acknowledgments (ACKs) to indicate successful receipt of data.

Acknowledgments help the sender determine which data has been received and what may need retransmission.

## Retransmission

If transmitted data is not acknowledged within the appropriate retransmission interval, TCP may retransmit it.

This allows TCP to recover from packet loss.

## Flow Control

Flow control prevents a sender from overwhelming the receiver.

TCP uses a receive window to advertise how much data the receiver can accept.

## Congestion Control

Congestion control helps prevent excessive traffic from overwhelming the network.

TCP adjusts its sending behavior based on network conditions.

Concepts include:
- Congestion window.
- Slow start.
- Congestion avoidance.
- Fast retransmit.
- Fast recovery.

## Flow Control vs. Congestion Control

| Flow Control | Congestion Control |
|---|---|
| Protects receiver | Protects network |
| Based on receiver capacity | Based on network conditions |
| Uses receive window | Uses congestion window |

## TCP Connection Termination

TCP commonly uses a four-segment FIN/ACK exchange to close a connection gracefully.

```text
Client                         Server
  |                               |
  | -------- FIN --------------> |
  | <-------- ACK -------------- |
  | <-------- FIN -------------- |
  | -------- ACK --------------> |
  |                               |
  |       Connection Closed      |
```

There are also scenarios involving RST, timeouts, and half-closed connections.

## Questions to Understand

- What is TCP?
- Why is TCP connection-oriented?
- Why do we need a three-way handshake?
- What happens during SYN, SYN-ACK, and ACK?
- What is a sequence number?
- How does TCP know data has arrived?
- What happens when a packet is lost?
- What is retransmission?
- What is a sliding window?
- What is flow control?
- What is congestion control?
- What happens when a connection is terminated?
- What is TIME_WAIT?
- What is a TCP reset?
- What happens when a server isn't listening on a port?
- Can TCP guarantee delivery forever?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 7. UDP and QUIC

## UDP Overview

UDP stands for User Datagram Protocol.

Unlike TCP, UDP is connectionless.

It sends independent datagrams without establishing a traditional connection first.

UDP does not inherently provide:
- Reliable delivery.
- Ordered delivery.
- Retransmission.
- Flow control.
- Congestion control.

It does provide a checksum mechanism for detecting certain transmission errors.

## TCP vs. UDP

| TCP | UDP |
|---|---|
| Connection-oriented | Connectionless |
| Reliable byte stream | Best-effort datagrams |
| Ordered delivery | No ordering guarantee |
| Retransmission | No inherent retransmission |
| Flow control | No built-in flow control |
| Congestion control | No built-in transport congestion control |
| Higher protocol overhead | Smaller protocol header |

UDP is useful when applications want to implement their own transport behavior or when low latency is important.

Examples:
- DNS.
- Real-time voice and video.
- Online gaming.
- QUIC.

## QUIC

QUIC is a modern transport protocol built on top of UDP.

HTTP/3 uses QUIC.

QUIC provides:
- Reliable delivery within individual streams.
- Encryption using TLS 1.3 integration.
- Multiplexed streams.
- Reduced connection establishment latency.
- Connection migration.

Unlike traditional TCP-based HTTP/2, loss affecting one QUIC stream does not inherently block delivery on all other streams.

## Questions to Understand

- What is UDP?
- Why would an application choose UDP over TCP?
- What is a datagram?
- What is QUIC?
- Why does HTTP/3 use UDP?
- How does QUIC provide reliability?
- What is head-of-line blocking?
- What is connection migration?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 8. TLS and HTTPS

## Overview

TLS stands for Transport Layer Security.

TLS provides security for communication between clients and servers.

HTTPS is HTTP carried over a secure connection, typically using TLS.

TLS provides:
- Confidentiality.
- Integrity.
- Authentication.

TCP itself does not encrypt application data.

## Why TLS Is Necessary

Without encryption, network traffic could potentially be:
- Read by an observer.
- Modified in transit.
- Impersonated by an attacker.

TLS helps protect against these threats.

## TLS Handshake

For a typical full TLS 1.3 handshake:

```text
Client                         Server
  |                               |
  | -------- ClientHello ------> |
  |                               |
  | <------- ServerHello -------- |
  | <------- EncryptedExtensions -|
  | <------- Certificate -------- |
  | <------- CertificateVerify -- |
  | <------- Finished ------------ |
  |                               |
  | -------- Finished ----------> |
  |                               |
  |       Secure Communication   |
```

### ClientHello

The client sends information about supported TLS versions, cryptographic parameters, and key exchange material.

### ServerHello

The server selects the cryptographic parameters and provides its key exchange information.

### Certificate

The server provides its digital certificate so the client can authenticate its identity.

### Certificate Validation

The browser verifies:
- The certificate chain.
- The certificate's validity period.
- The hostname.
- The trust relationship with a trusted certificate authority.
- Other applicable certificate constraints.

### Key Derivation

Both sides derive shared symmetric session keys.

### Secure Communication

Application data is now encrypted and authenticated.

## Symmetric vs. Asymmetric Encryption

### Symmetric Encryption

The same secret key is used to encrypt and decrypt data.

Advantages:
- Efficient.
- Fast.
- Appropriate for large amounts of data.

### Asymmetric Encryption

Uses a public/private key pair.

The keys have mathematically related roles in cryptographic operations.

Common uses include:
- Digital signatures.
- Authentication.
- Key establishment mechanisms.

### Why Use Both?

Asymmetric cryptography supports authentication and key establishment, while symmetric cryptography efficiently protects the actual data being exchanged.

## Certificates and Certificate Authorities

A digital certificate binds an identity, such as a domain name, to a public key.

Certificate authorities issue certificates under a system of trust.

Browsers maintain trusted root certificate information and validate certificate chains.

## Questions to Understand

- What is TLS?
- What is HTTPS?
- Why do we need encryption?
- What is symmetric encryption?
- What is asymmetric encryption?
- What is a public key?
- What is a private key?
- What is a digital signature?
- What is a certificate?
- What is a certificate authority?
- How does a browser trust a certificate?
- What is a man-in-the-middle attack?
- What happens if a certificate expires?
- What is a TLS session?
- What is the difference between TLS 1.2 and TLS 1.3?
- What is forward secrecy?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 9. HTTP Protocol

## Overview

HTTP stands for Hypertext Transfer Protocol.

HTTP is an application-layer protocol used for communication between clients and servers.

It defines:
- Request methods.
- Request and response structure.
- Headers.
- Status codes.
- Resource representations.
- Caching behavior.

HTTP is stateless at the protocol level.

This means the protocol does not inherently maintain application session state between independent requests.

Applications can implement sessions using cookies, tokens, databases, or other mechanisms.

## HTTP Request Structure

Example:

```http
GET /products?id=123 HTTP/1.1
Host: www.example.com
Accept: text/html
User-Agent: Chrome
Cookie: session=abc123
```

A request contains:
- Method.
- Request target.
- HTTP version or protocol framing.
- Headers.
- Optional body.

## HTTP Methods

| Method | Description |
|---|---|
| GET | Retrieve a resource |
| POST | Submit data |
| PUT | Replace a resource |
| PATCH | Partially modify a resource |
| DELETE | Delete a resource |
| HEAD | Retrieve headers without the response body |
| OPTIONS | Discover communication options |

## HTTP Status Codes

### 1xx – Informational
Request received; processing continues.

### 2xx – Success
Request was successfully received and handled.

Examples:
- 200 OK
- 201 Created
- 204 No Content

### 3xx – Redirection
Client needs to take additional action.

Examples:
- 301 Moved Permanently
- 302 Found
- 304 Not Modified

### 4xx – Client Errors
The request cannot be fulfilled as submitted.

Examples:
- 400 Bad Request
- 401 Unauthorized
- 403 Forbidden
- 404 Not Found
- 429 Too Many Requests

### 5xx – Server Errors
The server failed to fulfill an apparently valid request.

Examples:
- 500 Internal Server Error
- 502 Bad Gateway
- 503 Service Unavailable
- 504 Gateway Timeout

## HTTP Headers

Headers provide metadata and additional instructions.

Examples:

| Header | Purpose |
|---|---|
| Host | Identifies the requested host |
| Content-Type | Describes the body format |
| Content-Length | Indicates body length |
| Accept | Indicates acceptable response types |
| Authorization | Provides authentication credentials |
| Cookie | Sends applicable cookies |
| Set-Cookie | Instructs browser to store a cookie |
| Cache-Control | Controls caching behavior |

## Cookies

Cookies allow servers and browsers to maintain application-related state.

A server can return:

```http
Set-Cookie: session=abc123; Secure; HttpOnly; SameSite=Lax
```

The browser stores the cookie and sends it on subsequent applicable requests.

Important attributes:
- Secure.
- HttpOnly.
- SameSite.
- Domain.
- Path.
- Expires.
- Max-Age.

## HTTP Versions

### HTTP/1.1

- Text-based message syntax.
- Persistent connections.
- Multiple requests can reuse a connection.
- Browsers often use multiple connections to improve concurrency.

### HTTP/2

- Binary framing.
- Multiplexed streams.
- Header compression using HPACK.
- Stream prioritization mechanisms.

Multiple concurrent request/response streams can share a TCP connection.

TCP-level packet loss can still affect all streams on that connection.

### HTTP/3

- Uses QUIC.
- Runs over UDP.
- Integrates TLS 1.3.
- Supports multiplexed streams.
- Avoids TCP-level head-of-line blocking between independent streams.

## Questions to Understand

- What is HTTP?
- Why is HTTP stateless?
- What is the difference between GET and POST?
- What does idempotent mean?
- What are HTTP headers?
- What are cookies?
- What is the difference between cookies and local storage?
- What is a session?
- What is a redirect?
- What is a cache-control header?
- What is HTTP keep-alive?
- What is the difference between HTTP/1.1, HTTP/2, and HTTP/3?
- What is multiplexing?
- What is head-of-line blocking?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 10. Sending and Receiving Network Data

## Overview

Once the browser has established a connection and prepared an HTTP request, the data needs to travel through the operating system and network hardware.

This is where application-level networking interacts with the OS networking stack.

## High-Level Data Path

```text
Browser Application
        |
        v
Socket API
        |
        v
System Call
        |
        v
Kernel Networking Stack
        |
        v
TCP / UDP
        |
        v
IP Layer
        |
        v
Link Layer
        |
        v
Network Interface Card
        |
        v
Physical Network
```

The receiving machine processes incoming data through its networking stack and makes it available to the appropriate application socket.

## Sockets

A socket is an OS-provided abstraction for communication.

Applications commonly use socket APIs to:
- Create endpoints.
- Bind to local addresses.
- Listen for incoming connections.
- Accept connections.
- Connect to remote endpoints.
- Send data.
- Receive data.
- Close connections.

## Client Socket Lifecycle

A simplified TCP client lifecycle:

```text
socket()
   |
   v
connect()
   |
   v
send() / write()
   |
   v
recv() / read()
   |
   v
close()
```

## Server Socket Lifecycle

A simplified TCP server lifecycle:

```text
socket()
   |
   v
bind()
   |
   v
listen()
   |
   v
accept()
   |
   v
recv() / read()
   |
   v
send() / write()
   |
   v
close()
```

## Questions to Understand

- What is a socket?
- What is a file descriptor?
- What does bind() do?
- What does listen() do?
- What does accept() do?
- What does connect() do?
- What is the difference between send() and write()?
- What is the difference between recv() and read()?
- What happens when a process calls send()?
- What happens when data arrives at a network interface?
- What is a network interface card?
- What is DMA?
- What is a kernel buffer?
- What is a socket buffer?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 11. Server-Side Processing

## Overview

Once the HTTP request reaches the destination, it needs to be processed.

In a production environment, the destination IP address might belong to a CDN, reverse proxy, or load balancer rather than the actual application server.

The request may pass through multiple infrastructure components before reaching application logic.

## Typical Backend Architecture

```text
                  Client
                    |
                    v
                   CDN
                    |
                    v
              Load Balancer
                    |
          +---------+---------+
          |         |         |
          v         v         v
       Server 1  Server 2  Server 3
          |         |         |
          +---------+---------+
                    |
                    v
             Application Logic
                    |
          +---------+---------+
          |                   |
          v                   v
       Database             Cache
```

## CDN

A Content Delivery Network distributes content across geographically distributed edge locations.

Benefits:
- Reduced latency.
- Reduced origin-server load.
- Improved availability.
- Efficient delivery of static resources.

If the requested resource is cached, the CDN may return it without contacting the origin server.

## Reverse Proxy

A reverse proxy receives requests on behalf of backend servers.

It can provide:
- Routing.
- TLS termination.
- Load balancing.
- Caching.
- Request filtering.
- Access control.

## Load Balancer

A load balancer distributes requests across multiple backend servers.

Common strategies:
- Round robin.
- Weighted round robin.
- Least connections.
- Consistent hashing.
- Random selection.

Benefits:
- Scalability.
- Availability.
- Fault tolerance.
- Better resource utilization.

## Application Server

The application server performs business logic.

Typical responsibilities:
- Routing.
- Authentication.
- Authorization.
- Input validation.
- Request processing.
- Database access.
- Communication with other services.

## Database

The application may retrieve or modify persistent information.

Common database concepts:
- Tables.
- Rows.
- Indexes.
- Transactions.
- Queries.
- Replication.
- Consistency.

## Cache

A cache stores frequently accessed information to reduce the cost of retrieving it again.

Examples:
- Redis.
- Memcached.
- In-memory application caches.

Caching can reduce database load and response latency.

## Example Request

Imagine a user loads an account page.

1. Browser sends an HTTP request.
2. Request reaches a CDN or reverse proxy.
3. Request is forwarded to a load balancer if necessary.
4. Load balancer selects an application server.
5. Application validates the user's session.
6. Application retrieves account information.
7. Database or cache returns the requested information.
8. Application constructs a response.
9. Response is returned to the browser.

## Questions to Understand

- What is a CDN?
- What is a reverse proxy?
- What is a load balancer?
- What is horizontal scaling?
- What is vertical scaling?
- What is a database?
- What is a cache?
- What is a cache invalidation strategy?
- What is a database index?
- What is replication?
- What is a transaction?
- What is a microservice?
- What happens if a backend service becomes unavailable?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 12. Distributed Systems

## Overview

A distributed system consists of multiple independent computers or processes working together to provide a service.

Modern web applications are frequently distributed across multiple servers, services, databases, and geographic locations.

## Core Concepts

### Horizontal Scaling

Adding additional machines or instances to handle more workload.

### Vertical Scaling

Increasing the resources of an existing machine.

### Load Balancing

Distributing work across available servers.

### Fault Tolerance

The ability of a system to continue operating despite component failures.

### Redundancy

Maintaining multiple instances or copies of important components.

### Replication

Maintaining copies of data across multiple systems.

### Consistency

The degree to which different parts of a distributed system observe compatible versions of data.

### Availability

The ability of a system to respond to requests.

## CAP Theorem

[TO BE EXPANDED]

## Distributed Communication

Applications may communicate using:
- HTTP/REST.
- gRPC.
- Message queues.
- Event streams.
- Custom TCP protocols.

## Timeouts and Retries

A client may not receive a response within its expected time.

Possible reasons:
- Network latency.
- Server overload.
- Packet loss.
- Server failure.
- Database latency.

Retries can improve resilience but must be implemented carefully.

Repeatedly retrying an operation can make an overloaded system worse.

## Idempotency

An operation is idempotent if repeating it produces the same intended effect as performing it once.

This is important when implementing retries.

For example, a payment request should not accidentally charge someone multiple times because the client retried after a timeout.

## Questions to Understand

- What is a distributed system?
- Why do we distribute applications across multiple machines?
- What is horizontal scaling?
- What is vertical scaling?
- What is fault tolerance?
- What is replication?
- What is consistency?
- What is availability?
- What is the CAP theorem?
- What is eventual consistency?
- What happens if a request times out?
- Why are retries dangerous?
- What is idempotency?
- What is a circuit breaker?
- What is a message queue?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 13. HTTP Response

## Overview

After the application processes the request, the server sends an HTTP response back to the client.

The response contains:
- Status code.
- Headers.
- Optional response body.

Example:

```http
HTTP/2 200 OK
Content-Type: text/html
Cache-Control: max-age=3600

<!DOCTYPE html>
<html>
  <head>
    <title>Example</title>
  </head>
  <body>
    <h1>Hello World</h1>
  </body>
</html>
```

## Response Delivery

The response travels back through the network.

For TCP-based HTTPS:
1. Application data is protected by TLS.
2. TLS records are carried over TCP.
3. TCP segments the byte stream as needed.
4. IP routes packets toward the client.
5. The client's network stack receives the data.
6. TLS decrypts and authenticates the application data.
7. Browser processes the HTTP response.

## Multiple Resource Requests

The initial HTML document may reference:
- CSS.
- JavaScript.
- Images.
- Fonts.
- Videos.
- Other resources.

The browser may initiate additional requests to retrieve these resources.

## Questions to Understand

- What is an HTTP response?
- What is a status code?
- What is Content-Type?
- What is Content-Length?
- What is chunked transfer encoding?
- What is response caching?
- What is a redirect?
- What happens if the server returns a 404?
- What happens if the server returns a 500?
- How does the browser retrieve additional resources?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 14. Browser Rendering

## Overview

Once the browser receives HTML, it must parse the document and construct a visual representation of the page.

The browser performs several major operations.

## Rendering Pipeline

```text
HTML
 |
 v
DOM Construction
 |
 |
CSS
 |
 v
CSSOM Construction
 |
 v
Render Tree
 |
 v
Layout
 |
 v
Paint
 |
 v
Compositing
 |
 v
Displayed Page
```

## DOM

DOM stands for Document Object Model.

The browser parses HTML and creates a tree representing the document's structure.

Example:

```html
<html>
  <body>
    <h1>Hello</h1>
    <p>World</p>
  </body>
</html>
```

Conceptually:

```text
Document
  |
  html
    |
    body
    |
    +--- h1
    |     |
    |     +--- "Hello"
    |
    +--- p
          |
          +--- "World"
```

## CSSOM

CSSOM stands for CSS Object Model.

The browser processes CSS rules into a representation used to determine styling.

## Render Tree

The render tree combines document structure and styling information to determine which elements need to be rendered.

## Layout

The browser determines the size and position of rendered elements.

## Paint

The browser generates drawing operations for visual elements.

Examples:
- Text.
- Borders.
- Backgrounds.
- Shadows.

## Compositing

The browser combines layers into the final image displayed on screen.

## JavaScript

JavaScript can:
- Modify the DOM.
- Modify CSS.
- Add or remove elements.
- Initiate network requests.
- Update application state.

These changes can cause additional rendering work.

## Questions to Understand

- What is the DOM?
- What is the CSSOM?
- What is the render tree?
- What is layout?
- What is paint?
- What is compositing?
- What is reflow?
- What is repaint?
- What happens when JavaScript modifies the DOM?
- Why can JavaScript block HTML parsing?
- What is the difference between async and defer?
- What is the critical rendering path?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 15. Operating Systems Fundamentals

## Overview

The operating system manages hardware and provides abstractions that applications use.

Networking applications rely on the OS for:
- Process management.
- Memory management.
- Thread scheduling.
- Network communication.
- File descriptors.
- System calls.
- I/O management.

## Processes

A process is an executing program with its own virtual address space and associated operating system resources.

A process typically contains:
- Code.
- Data.
- Heap.
- Stack.
- Open file descriptors or handles.
- Other OS-managed resources.

## Threads

A thread is an execution unit scheduled by the operating system.

Threads within the same process share many resources, including the process's address space.

Each thread has its own execution context and stack.

## Process vs. Thread

| Process | Thread |
|---|---|
| Separate process address space | Shares process address space |
| More isolation | Less isolation |
| Higher resource overhead in general | Lower creation overhead in general |
| Communicates through IPC or shared resources | Can communicate through shared memory |

## System Calls

A system call allows a user-space application to request services from the kernel.

Examples:
- open()
- read()
- write()
- socket()
- connect()
- accept()
- send()
- recv()

## User Space vs. Kernel Space

User space is where ordinary applications execute.

Kernel space is where the OS kernel manages privileged operations and hardware resources.

Applications use system calls to request kernel services.

## Context Switching

A context switch occurs when the CPU stops executing one thread or process and switches to another execution context.

Context switching involves saving and restoring execution state.

## Questions to Understand

- What is an operating system?
- What is a process?
- What is a thread?
- What is virtual memory?
- What is a system call?
- What is kernel space?
- What is user space?
- What is a context switch?
- What is an interrupt?
- What is a file descriptor?
- How does the OS schedule threads?
- How does an application communicate with the kernel?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 16. Concurrency and Multithreading

## Overview

Concurrency allows multiple operations to make progress during overlapping periods of time.

Parallelism means multiple operations execute simultaneously.

Modern network servers frequently use concurrency to process multiple requests efficiently.

## Common Concurrency Models

### Thread Per Connection

Each connection is handled by a separate thread.

Advantages:
- Straightforward programming model.
- Blocking operations are relatively easy to reason about.

Disadvantages:
- Thread overhead.
- Memory consumption.
- Context-switching overhead.
- Scalability limitations.

### Thread Pool

A fixed or controlled number of worker threads handle incoming work.

Advantages:
- Limits thread creation overhead.
- Controls concurrency.
- Reuses worker threads.

### Event-Driven Architecture

An event loop processes events and schedules work when I/O becomes ready.

Advantages:
- Efficient handling of many connections.
- Avoids requiring a dedicated thread per connection.

### Asynchronous I/O

Allows an application to initiate I/O and continue performing other work while waiting for completion.

## Synchronization

When multiple threads access shared data, synchronization may be required.

Common mechanisms:
- Mutexes.
- Read/write locks.
- Semaphores.
- Condition variables.
- Atomic operations.

## Race Conditions

A race condition occurs when behavior depends on the timing or ordering of concurrent operations.

## Deadlocks

A deadlock occurs when multiple execution contexts become permanently blocked waiting for resources held by one another.

## Questions to Understand

- What is concurrency?
- What is parallelism?
- What is a race condition?
- What is a deadlock?
- What is a mutex?
- What is a semaphore?
- What is an atomic operation?
- What is a condition variable?
- What is a thread pool?
- What is an event loop?
- What is asynchronous I/O?
- What is blocking I/O?
- How would you design a concurrent network server?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 17. Performance and Reliability

## Overview

Production systems need to provide predictable performance and remain available under varying workloads and failure conditions.

## Latency

Latency is the time required for an operation to complete.

Sources of latency:
- DNS lookup.
- Connection establishment.
- TLS handshake.
- Network transmission.
- Server processing.
- Database queries.
- Browser rendering.

## Throughput

Throughput measures how much work a system completes over a period of time.

Examples:
- Requests per second.
- Bytes per second.
- Messages per second.

## Bandwidth

Bandwidth represents the capacity of a communication channel.

Bandwidth and latency are different concepts.

A connection can have high bandwidth but high latency.

## Bottlenecks

Common bottlenecks include:
- CPU utilization.
- Memory pressure.
- Network bandwidth.
- Network latency.
- Disk I/O.
- Database queries.
- Lock contention.
- Thread scheduling.

## Reliability Concepts

- Timeouts.
- Retries.
- Backoff.
- Rate limiting.
- Circuit breakers.
- Health checks.
- Redundancy.
- Failover.
- Monitoring.

## Questions to Understand

- What is latency?
- What is throughput?
- What is bandwidth?
- What is a bottleneck?
- How would you improve request latency?
- How would you handle overload?
- What is rate limiting?
- What is exponential backoff?
- What is a circuit breaker?
- How do you measure system performance?
- What is a percentile latency?
- What is the difference between average latency and p99 latency?

## Deeper Technical Details

[TO BE EXPANDED]

---

# 18. Failure Scenarios and Troubleshooting

Understanding what happens when things fail is just as important as understanding the successful request lifecycle.

## Scenario 1: DNS Resolution Fails

Possible causes:
- DNS resolver unavailable.
- Incorrect DNS configuration.
- Domain doesn't exist.
- Network connectivity problems.

Expected result:
The browser cannot resolve the hostname and cannot proceed with the normal connection process.

## Scenario 2: TCP Connection Fails

Possible causes:
- Server unavailable.
- Firewall blocking traffic.
- Port not listening.
- Routing failure.
- Connection timeout.

Expected result:
The client cannot establish the TCP connection.

## Scenario 3: TLS Certificate Invalid

Possible causes:
- Expired certificate.
- Hostname mismatch.
- Untrusted certificate authority.
- Invalid certificate chain.

Expected result:
The browser generally blocks or warns about the connection.

## Scenario 4: Server Returns 500

The request successfully reached a server, but the server encountered an internal error while processing it.

## Scenario 5: Server Is Overloaded

Possible symptoms:
- Increased latency.
- Connection timeouts.
- 503 responses.
- Requests dropped or rejected.

Possible mitigations:
- Load balancing.
- Rate limiting.
- Scaling.
- Caching.
- Backpressure.

## Scenario 6: Database Is Unavailable

The application may fail to process requests that require database access.

Potential solutions:
- Fail gracefully.
- Use cached data where appropriate.
- Retry carefully.
- Recover database availability.
- Return an appropriate error.

## Scenario 7: Packet Loss

TCP may retransmit missing data.

This can increase latency and reduce throughput.

## Scenario 8: Client Times Out

A client timeout does not necessarily mean the server failed to process the request.

The server may have completed the operation, but the response may have been delayed or lost.

This creates important considerations for retries and idempotency.

## Additional Scenarios

[TO BE EXPANDED]

---

# 19. Advanced Networking Topics

This section is reserved for more detailed networking concepts that may come up during technical follow-up questions.

## Topics

- [ ] TCP sliding window.
- [ ] TCP congestion control algorithms.
- [ ] TCP slow start.
- [ ] TCP fast retransmit.
- [ ] TCP TIME_WAIT.
- [ ] TCP connection states.
- [ ] TCP selective acknowledgments.
- [ ] Network byte order.
- [ ] MTU and MSS.
- [ ] Packet fragmentation.
- [ ] Path MTU discovery.
- [ ] ARP.
- [ ] ICMP.
- [ ] Subnetting.
- [ ] CIDR.
- [ ] NAT.
- [ ] VLANs.
- [ ] DHCP.
- [ ] Routing tables.
- [ ] BGP.
- [ ] IPv4 vs. IPv6.
- [ ] DNS over HTTPS.
- [ ] DNS over TLS.
- [ ] QUIC internals.
- [ ] TLS session resumption.
- [ ] Zero-copy networking.
- [ ] Kernel bypass networking.
- [ ] Network interface queues.
- [ ] Interrupts and polling.
- [ ] RSS (Receive Side Scaling).

## Notes

[TO BE EXPANDED]

---

# 20. Interview Question Bank

Use these questions to test whether you can explain the underlying concepts without relying on notes.

## Browser and Web Fundamentals

1. What happens when you enter a URL and press Enter?
2. What is a URL?
3. What is an HTTP request?
4. What is an HTTP response?
5. What happens when you refresh a webpage?
6. What happens when you click a link?
7. What is browser caching?
8. What is the DOM?

## DNS

1. What is DNS?
2. Why do we need DNS?
3. Explain the complete DNS resolution process.
4. What is a recursive resolver?
5. What is an authoritative nameserver?
6. What is an A record?
7. What is a CNAME?
8. What is TTL?
9. Why does DNS commonly use UDP?
10. What happens if DNS resolution fails?

## TCP and UDP

1. What is TCP?
2. What is UDP?
3. What are the differences between TCP and UDP?
4. Explain the TCP three-way handshake.
5. Why do we need the three-way handshake?
6. What is a sequence number?
7. What is an acknowledgment?
8. How does TCP handle packet loss?
9. What is flow control?
10. What is congestion control?
11. What is a sliding window?
12. What happens when a TCP connection closes?
13. What is TIME_WAIT?
14. What is a socket?
15. What is a port?

## TLS and Security

1. What is TLS?
2. Why do we need HTTPS?
3. Explain the TLS handshake.
4. What is symmetric encryption?
5. What is asymmetric encryption?
6. What is a certificate?
7. What is a certificate authority?
8. How does the browser validate a certificate?
9. What is a man-in-the-middle attack?
10. What is forward secrecy?

## HTTP

1. What is HTTP?
2. Why is HTTP stateless?
3. What is a cookie?
4. What is a session?
5. What is the difference between GET and POST?
6. What is an idempotent request?
7. What is HTTP keep-alive?
8. What is HTTP/2 multiplexing?
9. What is the difference between HTTP/2 and HTTP/3?
10. What is head-of-line blocking?

## Operating Systems

1. What is a process?
2. What is a thread?
3. What is the difference between a process and a thread?
4. What is a system call?
5. What is kernel space?
6. What is user space?
7. What is virtual memory?
8. What is a context switch?
9. What is an interrupt?
10. What is a file descriptor?

## Systems and Distributed Architecture

1. What is a load balancer?
2. What is a reverse proxy?
3. What is a CDN?
4. What is horizontal scaling?
5. What is vertical scaling?
6. What is a database index?
7. What is a cache?
8. What is replication?
9. What is eventual consistency?
10. What is fault tolerance?
11. How do you handle a failed server?
12. How would you handle one million concurrent requests?
13. What happens when a request times out?
14. Why are retries dangerous?
15. What is a circuit breaker?

## Advanced Reasoning Questions

1. What happens if a packet is lost during a TCP connection?
2. What happens if a server receives two requests simultaneously?
3. How does an OS know which application should receive incoming network data?
4. What happens if two processes attempt to bind to the same port?
5. How would you design a high-throughput TCP server?
6. How would you diagnose a slow website?
7. How would you distinguish a DNS issue from a TCP connectivity issue?
8. How would you handle a server that accepts connections but never responds?
9. What happens if the server processes a request but the client never receives the response?
10. How would you minimize latency in a distributed application?

---

# 21. Mock Interview Notes

Use this section to record questions that come up during practice and areas that need improvement.

## Mock Interview 1

**Question:**

What happens when you enter a URL into your browser?

**My Explanation:**

[TO BE FILLED]

**Follow-up Questions:**

[TO BE FILLED]

**Concepts I Struggled With:**

[TO BE FILLED]

**Topics to Review:**

[TO BE FILLED]

## Mock Interview 2

**Question:**

[TO BE FILLED]

**My Explanation:**

[TO BE FILLED]

**Follow-up Questions:**

[TO BE FILLED]

**Concepts I Struggled With:**

[TO BE FILLED]

**Topics to Review:**

[TO BE FILLED]

## Additional Notes

[TO BE FILLED]

---

# 22. Additional Study Resources

## Networking

- [Beej's Guide to Network Programming](https://beej.us/guide/bgnet/)
- [Cloudflare Learning Center](https://www.cloudflare.com/learning/)
- [Computer Networking: A Top-Down Approach](https://gaia.cs.umass.edu/kurose_ross/index.php)

## Web and HTTP

- [MDN Web Docs](https://developer.mozilla.org/en-US/docs/Web)
- [MDN – How the Web Works](https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Environment_setup/How_the_web_works)
- [RFC 9110 – HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110)
- [RFC 9113 – HTTP/2](https://www.rfc-editor.org/rfc/rfc9113)
- [RFC 9114 – HTTP/3](https://www.rfc-editor.org/rfc/rfc9114)

## TCP/IP and DNS

- [RFC 9293 – TCP](https://www.rfc-editor.org/rfc/rfc9293)
- [RFC 1034 – DNS Concepts](https://www.rfc-editor.org/rfc/rfc1034)
- [RFC 1035 – DNS Implementation](https://www.rfc-editor.org/rfc/rfc1035)

## TLS and Security

- [RFC 8446 – TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [Cloudflare – What is HTTPS?](https://www.cloudflare.com/learning/ssl/what-is-https/)

## Operating Systems

- [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/)
- [Linux Manual Pages](https://man7.org/linux/man-pages/)

---

# Final Study Checklist

Before the interview, I should be able to:

- [ ] Explain the entire URL-to-rendering lifecycle without notes.
- [ ] Explain DNS resolution in detail.
- [ ] Explain the TCP three-way handshake.
- [ ] Explain TCP reliability mechanisms.
- [ ] Explain the difference between TCP and UDP.
- [ ] Explain IP addressing and routing.
- [ ] Explain the TLS handshake.
- [ ] Explain symmetric and asymmetric encryption.
- [ ] Explain HTTP request and response structures.
- [ ] Compare HTTP/1.1, HTTP/2, and HTTP/3.
- [ ] Explain sockets and the socket lifecycle.
- [ ] Explain how network data moves through the OS.
- [ ] Explain processes, threads, and concurrency.
- [ ] Explain load balancing and backend request processing.
- [ ] Explain caching and databases.
- [ ] Explain how browsers render webpages.
- [ ] Reason through common network failure scenarios.
- [ ] Answer follow-up questions without relying on memorization.

**Final goal:** Be able to explain not just what happens when a website loads, but why each component exists, how it works internally, how it interacts with other components, and what happens when it fails.