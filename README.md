# Booking Server

This project is a backend server containerized with Docker. Follow the steps below to set up and run the application on your local machine.

---

## 🚀 Getting Started

To launch the server, you need to have **Docker** and **Docker Compose** installed.

### Installation Steps

1. **Create the Docker Network**
   The containers communicate through a shared network. Run this command to create it:

   ```bash
   docker network create booking_net
   ```

2. **Build and Run the Containers**
   Use Docker Compose to build the images and start the services in the background:

   ```bash
   docker compose up -d --build
   ```

---

## 🛠 Useful Commands

| Action | Command |
| :--- | :--- |
| **Stop services** | `docker compose down` |
| **View logs** | `docker compose logs -f` |
| **Check status** | `docker ps` |

## 📝 Notes
* Ensure that port **8000** (or your configured port) is not being used by another application.
* If you are using Linux and encounter permission issues, you may need to run these commands with `sudo`.
---
