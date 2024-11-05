ARG PYTHON_VERSION=3.10
FROM python:${PYTHON_VERSION}-slim-bullseye AS base-setup

RUN apt-get update && \
    apt-get install -y \
        apt-file \
        python3-dev \
        build-essential \
        libpq-dev \
        wget \
        curl \
        libc6 \
        unzip \
        tzdata
 
# Set timezone to IST
ENV TZ=Asia/Kolkata

FROM base-setup AS chrome-setup
ARG CHROME_DRIVER_VERSION=127.0.6533.72
#Install Chrome
RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - \
    && sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
RUN apt-get -y update \
    && apt-get install -y google-chrome-stable

# install chromedriver
RUN wget -O /tmp/chromedriver.zip https://storage.googleapis.com/chrome-for-testing-public/${CHROME_DRIVER_VERSION}/linux64/chromedriver-linux64.zip \
    && unzip /tmp/chromedriver.zip -d /tmp/chromedriver \
    && mv /tmp/chromedriver/chromedriver-linux64/chromedriver /usr/bin/chromedriver \
    && rm -rf /tmp/chromedriver.zip /tmp/chromedriver

# Stage 3: Python dependencies and final setup
FROM chrome-setup AS python-setup
# Copy and install Python requirements
COPY requirement.txt requirement.txt
RUN pip3 install -r requirement.txt \
    && rm requirement.txt

# Create directory and copy wheel files
RUN mkdir qb_libs
RUN bash rebuild.sh
COPY ./dist_packages/*.whl qb_libs/

# Install QB utilities
RUN pip3 uninstall qb_libs/qb_utilities*.whl || true \
    && pip3 install qb_libs/qb_utilities*.whl \
    && pip3 uninstall -y kafka

# Clean up unnecessary files and packages
RUN apt-get clean \
    && rm -rf /var/lib/apt/lists/* \
    && rm -rf /root/.cache/pip/*