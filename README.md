# vqt_utilities

## Getting started

This project has the common functions used accross vqt modules such as controller, trade manager, strategies and order management

To build the library run the rebuild.sh

To create the parent vqt core image run following command

docker build -t vqt_core_base_image:1.0 .

$ aws ecr get-login-password --region ap-south-1 | docker login --username AWS --password-stdin 633903123465.dkr.ecr.ap-south-1.amazonaws.com

$ docker build -t vqt-core-base-image:1.0 .

$ docker tag vqt-core-base-image:1.0 633903123465.dkr.ecr.ap-south-1.amazonaws.com/vqt-core-base-image:1.0

$ docker push 633903123465.dkr.ecr.ap-south-1.amazonaws.com/vqt-core-base-image:1.0