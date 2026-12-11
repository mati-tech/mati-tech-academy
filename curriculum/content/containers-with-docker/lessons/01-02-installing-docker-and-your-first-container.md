---
title: Installing Docker and your first container
module: 1
position: 2
minutes: 25
objectives:
  - Install Docker Desktop or Docker Engine and check it works
  - Run your first containers, including an interactive one
  - Remove containers you no longer need
  - Know what to do if images can't be downloaded from Docker Hub
skills: [docker-containers]
sources:
  - title: "Docker documentation: Get Docker"
    url: https://docs.docker.com/get-started/get-docker/
  - title: "Docker Desktop license agreement"
    url: https://docs.docker.com/subscription/desktop-license/
  - title: "Docker documentation: docker container run"
    url: https://docs.docker.com/reference/cli/docker/container/run/
---

## Why this matters

You learn Docker by using it. In this lesson you'll install it, run your first containers, and learn the few commands that you'll use every day.

## Installing Docker

- **Windows and macOS:** install **Docker Desktop** from the official site (docs.docker.com, "Get Docker"). On Windows it uses WSL 2 (the Windows Subsystem for Linux), which the installer helps you set up. On Macs with Apple chips, choose the Apple silicon version.
- **Linux:** install **Docker Engine** using the official instructions for your distribution (Ubuntu, Debian, Fedora and others), or Docker Desktop for Linux. The packages in some distributions' own repositories are older; the official instructions keep you up to date.

**Licence:** Docker Desktop is free for personal use, education, non-commercial open-source projects, and small businesses with fewer than 250 employees **and** less than 10 million US dollars in annual revenue. Larger companies need a paid subscription. Docker Engine on Linux is open source and free.

On Linux, Docker commands need administrator rights. Either prefix them with `sudo`, or add your user to the `docker` group as the official "post-installation" guide explains. Be aware that membership of the `docker` group is effectively equivalent to root access on that machine.

Check the installation:

```bash
docker version
```

It prints a **Client** section (the `docker` command you type) and a **Server** section (the Docker Engine, a background service called the **daemon**, which actually runs containers). If you only see the client and an error like "Cannot connect to the Docker daemon", Docker isn't running: start Docker Desktop, or on Linux run `sudo systemctl start docker`.

## Your first container

```bash
docker run hello-world
```

Docker looks for the image `hello-world` on your computer, doesn't find it, downloads ("pulls") it from **Docker Hub**, Docker's public image registry, creates a container from it and runs it. The container prints a message starting with **"Hello from Docker!"** and explaining these steps, then exits.

Run the same command again: this time there's no download, because the image is now stored locally.

## An interactive container

```bash
docker run -it --rm alpine sh
```

- `alpine` is a very small Linux distribution image (a few megabytes).
- `-it` connects your terminal to the container interactively (`-i` keeps input open, `-t` gives you a terminal).
- `sh` is the command to run inside: a shell.
- `--rm` deletes the container automatically when it exits.

You now have a prompt **inside** the container. Try:

```bash
cat /etc/os-release
ls /
whoami
exit
```

You'll see Alpine Linux, its own filesystem, and that you're `root` inside the container (lesson 5.1 explains why that's worth changing for real apps). Anything you install or change here disappears when the container is removed.

## Listing and removing containers

Containers that exit aren't deleted unless you used `--rm`:

```bash
docker ps        # running containers
docker ps -a     # all containers, including stopped ones
```

Each container has an ID and a name (Docker invents a random name such as `quirky_tesla` if you don't give one). Remove stopped containers by ID or name:

```bash
docker rm quirky_tesla
docker container prune     # remove all stopped containers (asks for confirmation)
```

## If Docker Hub isn't reachable

Pulling images needs access to a registry, usually Docker Hub. Access can fail because of network restrictions: for example, since May 2024 many users in Russia have been unable to use Docker Hub directly. Options, depending on your situation:

- Use a **registry mirror** provided by your company or cloud provider (many hosting providers publish one). Docker Engine can be configured to use a mirror with the `registry-mirrors` setting in its `daemon.json` configuration file; Docker Desktop has the same setting under Settings → Docker Engine.
- Pull from another registry that hosts the images you need, such as GitHub Container Registry (`ghcr.io`), and use full image names.
- Ask your teacher or administrator which mirror your organisation uses.

Only use mirrors you trust: an image runs code on your computer.

## Common mistakes

- **The daemon isn't running.** Start Docker Desktop or the `docker` service.
- **Forgetting `-it` for interactive programs.** Without it, a shell exits immediately.
- **Piles of stopped containers.** Use `--rm` for one-off containers and `docker container prune` now and then.
- **Wrong architecture.** If an image has no version for your processor, you'll see a platform warning or an `exec format error`.

## Try it

1. Run `docker run --rm alpine echo "Hello from Alpine"`. What happens, and does a stopped container remain?
2. Run `docker run -it --rm python:3.13-slim python` and calculate `2 ** 100` in the Python prompt. Exit with `exit()`.

Possible answers: 1. Docker runs `echo` inside an Alpine container, prints the text and exits; because of `--rm`, `docker ps -a` doesn't list it. 2. You get Python 3.13 without installing it on your computer; the result is 1267650600228229401496703205376.

## Summary

- Install Docker Desktop (Windows, macOS) or Docker Engine (Linux); check with `docker version`.
- `docker run IMAGE` pulls the image if needed, creates a container and runs it; `-it` for interactive use, `--rm` to clean up.
- `docker ps -a` lists containers; `docker rm` and `docker container prune` remove them.
- If Docker Hub is blocked, use a trusted registry mirror or another registry.

## Key terms

- **Docker daemon (Docker Engine):** The background service that builds and runs containers.
- **Docker client:** The `docker` command that sends requests to the daemon.
- **Docker Hub:** Docker's public registry of images.
- **Pull:** Download an image from a registry.
- **Registry mirror:** A copy of a registry, used when the original is slow or unreachable.
