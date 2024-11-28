FROM python:3.10-slim-bullseye

RUN apt-get update
RUN apt-get install -y apt-file
RUN apt-get install -y python3-dev build-essential
RUN apt-get install -y libpq-dev
RUN apt-get install -y wget curl
RUN apt-get install -y libc6
RUN apt-get install -y unzip
# Set timezone to IST
RUN apt-get install -y tzdata
ENV TZ=Asia/Kolkata

RUN wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add -
RUN sh -c 'echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google-chrome.list'
RUN apt-get -y update
RUN apt-get install -y google-chrome-stable

# install chromedriver
RUN apt-get install -y unzip
#RUN wget -O /tmp/chromedriver.zip http://chromedriver.storage.googleapis.com/`curl -sS chromedriver.storage.googleapis.com/LATEST_RELEASE`/chromedriver_linux64.zip
RUN wget -O /tmp/chromedriver.zip https://storage.googleapis.com/chrome-for-testing-public/127.0.6533.72/linux64/chromedriver-linux64.zip
# List the contents of the ZIP file
RUN unzip -l /tmp/chromedriver.zip
# Extract the contents to a temporary directory
RUN unzip /tmp/chromedriver.zip -d /tmp/chromedriver

# Move the ChromeDriver executable to /usr/bin/
RUN mv /tmp/chromedriver/chromedriver-linux64/chromedriver /usr/bin/chromedriver

#RUN unzip /tmp/chromedriver.zip chromedriver -d /usr/bin/

RUN chromedriver --version

COPY requirement.txt requirement.txt

RUN pip3 install -r requirement.txt

RUN rm requirement.txt

RUN mkdir qb_libs

COPY ./dist_packages/*.whl qb_libs/


#install qb utilities library
RUN pip3 uninstall qb_libs/qb_utilities*.whl

RUN pip3 install qb_libs/qb_utilities*.whl


RUN pip3 uninstall -y kafka
