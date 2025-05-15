ARG ECR_URL=fell-back
ARG BRANCH=latest

FROM ${ECR_URL}/qb-live/base-image:${BRANCH}

COPY . /build
RUN cd /build \
    && pip3 install -r requirement.txt \
    && pip3 install build \
    && rm requirement.txt

RUN cd /build \
    && mkdir /qb_libs \
    && python3 -m build \
    && mv dist/*.whl /qb_libs/

# Install QB utilities
RUN pip3 install /qb_libs/qb_utilities*.whl 

COPY .env /qb_libs 
# Clean up unnecessary files and packages
RUN rm -rf /root/.cache/pip/*