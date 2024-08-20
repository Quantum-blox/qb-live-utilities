# QB Utilities

## Overview

This project contains common functions used across various QB modules, including the controller, trade manager, strategies, and order management.

## Getting Started

### Building the Library

To build the library, run the `rebuild.sh` script.

### Chrome and ChromeDriver Setup

Ensure that you have the same version of Google Chrome and ChromeDriver installed. If the versions do not match, download the correct version. After downloading, move the ChromeDriver to the following path: `/usr/bin/chromedriver`.

### Docker Containerization

For Docker containerization, use the base image `python:3.8-slim-bullseye`.

To build the utilities with Docker, run the following command:

```bash
docker build -t base_utilities .
```

This will create a Docker image named `base_utilities`.