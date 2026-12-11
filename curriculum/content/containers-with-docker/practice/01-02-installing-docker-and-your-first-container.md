---
title: Explore containers from the command line
kind: homework
submit: text
points: 10
minutes: 40
---

## Task

1. Run `docker version` and note the client and server (engine) versions.
2. Run `hello-world`. In your own words, list the four steps its message says Docker took.
3. Start an interactive `alpine` container with `--rm`. Inside it, show the Linux version (`cat /etc/os-release`), your user (`whoami`) and the processes (`ps`). How many processes are there, and why so few?
4. Run `python:3.13-slim` with the command `python -c "import sys; print(sys.version)"`. Then run the same image's Python interactively and compute something of your choice.
5. List all containers (including stopped ones), then remove every stopped container with one command.
6. Pull `nginx:1.27` and `nginx:1.27-alpine`, and compare their sizes with `docker images`. Which would you choose for a small website, and why?

If Docker Hub isn't reachable from your network, configure a trusted registry mirror first (lesson 1.2) and say which one you used.

## What to hand in

The commands you ran, the important lines of output (shortened where long), and your answers to the questions in steps 2, 3 and 6.

## How it's graded

| Criterion | Points |
| --- | --- |
| Docker installed and versions reported | 1 |
| hello-world steps explained correctly | 2 |
| Interactive container explored; few processes explained (only the shell and ps run inside) | 3 |
| Python image used non-interactively and interactively | 2 |
| Containers listed and cleaned; image sizes compared with a reasoned choice | 2 |
