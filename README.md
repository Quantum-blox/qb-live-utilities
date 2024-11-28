# QB Utilities


### Building the Library
First, install the necessary packages listed in requirements.txt.

##### Chrome and ChromeDriver Setup

Ensure that you have the same version of Google Chrome and ChromeDriver installed. If the versions do not match, download the correct version. After downloading, move the ChromeDriver to the following path: `/usr/bin/chromedriver`.

### Build Steps

To build the library, run the `rebuild.sh` script.


### Docker Containerization

For Docker containerization, use the base image `python:3.8-slim-bullseye`.

To build the utilities with Docker, run the following command:

```bash
docker build -t base_utilities .
```

This will create a Docker image named `base_utilities`.