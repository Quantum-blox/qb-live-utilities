FROM python:3.8-slim-bullseye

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
RUN wget -O /tmp/chromedriver.zip http://chromedriver.storage.googleapis.com/`curl -sS chromedriver.storage.googleapis.com/LATEST_RELEASE`/chromedriver_linux64.zip
RUN unzip /tmp/chromedriver.zip chromedriver -d /usr/local/bin/

COPY requirement.txt requirement.txt

RUN pip3 install -r requirement.txt

RUN rm requirement.txt

RUN mkdir vqt_libs

#COPY ./dist_packages/*.whl vqt_libs/

#install vqt utilities library
RUN pip3 install vqt_libs/vqt_utils*.whl
#install vqt base strategy library
#RUN pip3 install vqt_libs/vqt_base_strategy*.whl

RUN pip3 uninstall -y kafka
