# On-Demand Private Network File Downloader

An asynchronous architectural solution designed to stream files (~100MB+) from on-premise systems located inside private networks (behind NAT/firewalls) directly to a cloud server on demand.

## Architecture Highlights
- **Control Plane:** Persistent outbound WebSockets bypass local inbound firewall blockages seamlessly.
- **Data Plane:** Memory-efficient, generator-driven HTTP chunked streaming limits memory footprints to a maximum of 1MB on both client and server instances, ensuring horizontal infrastructure scalability.

## Installation & Setup

1. **Clone or Extract the Directory:** Ensure both `server.py` and `client.py` reside in your workspace.
2. **Install Dependencies:**
   ```bash
   pip install fastapi uvicorn websockets httpx