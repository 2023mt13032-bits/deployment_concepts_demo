# 1. Start from a small Linux that already has Python 3.12
FROM python:3.12-slim

# 2. Work inside a folder called /app
WORKDIR /app

# 3. Copy the library list first, and install the libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Then copy our code
COPY main.py .

# 5. The app listens on port 8000
EXPOSE 8000

# 6. The command that starts the app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

# The Dockerfile is the recipe. Docker follows it from top to bottom.
# .dockerignore lists what stays out of the box: junk files, passwords (.env) and data files.
# The libraries are copied and installed before the code on purpose.

# to build the docker image
# Run this command:  docker build -t hims-api:1.0 .

# to view docker images
# docker images

# Concept: image. The build turns the recipe into an image, a sealed lunchbox containing Linux, Python 3.12, FastAPI and our code.
# hims-api is its name, and 1.0 is a version tag, so we always know which version we're running.
# The size column shows a couple of hundred MB. A virtual machine with a full operating system would be several GB.

# To run a container
# run this command: docker run -d --name hims1 -p 8000:8000 hims-api:1.0

# Concept: container. A container is a running copy of the image.

# -d runs it in the background.
# --name hims1 gives it a name.
# -p 8000:8000 is port mapping: door 8000 of the Codespace leads to door 8000 inside the container.
# Without it, nobody could reach the API.

# Look at running containers and their logs
# docker ps
# docker logs hims1

# docker ps lists what's running. 
# docker logs shows what the app printed, including one line for every request you made in /docs.

# command: docker exec hims1 cat /etc/os-release
# command: cat /etc/os-release
# Concept: Concept: the first command asks inside the container and reports Debian. 
# The second asks the Codespace and reports Ubuntu.
# The container has its own files and its own Python, but it shares the host's kernel (the core of the operating system).
# That's why it's light and starts in seconds.


# Many containers from one image, and the environment variable
# run this:  docker run -d --name hims2 -p 8001:8000 -e HOSPITAL_NAME="Gandhi Hospital" hims-api:1.0

# Concept:
# One image can start many containers. This is how an app serves more users: run more copies.
# Each container is separate. They don't share memory.
# The same image behaves differently depending on the environment variable it's given. The code is unchanged.

# Layer caching, or why rebuilds are fast
# In main.py, change the ward of patient 1 from "Cardiology" to "Cardiology ICU", save, and rebuild with a new version tag:
# run this command: docker build -t hims-api:1.1 .

# Concept: layers. Watch the output. The pip install step says CACHED and the build takes a few seconds. 
# Each line of the Dockerfile is a saved checkpoint, like in a video game. 
# Only the code changed, so Docker reused the library-install checkpoint and redid only the last steps. 
# That's why we copied requirements.txt before main.py.

#Containers are disposable
# docker stop hims1 hims2
# docker rm hims1 hims2
# Concept: removing a container throws away everything that happened inside it. 
# The image stays unchanged and you can always start a fresh copy. 
# Data that must survive (a hospital's patients!) needs a volume or a database.

# Registry
# Concept: to get the image onto the hospital's server, we'd push it to a registry, 
# such as Docker Hub or GitHub's own, and the server would pull it. 
# A registry is an app store for images.
# the flow is: Dockerfile → build → image → push → pull → run.