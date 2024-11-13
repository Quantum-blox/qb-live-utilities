FROM 739275468734.dkr.ecr.ap-south-1.amazonaws.com/algo/base-image:latest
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

# Clean up unnecessary files and packages
RUN rm -rf /root/.cache/pip/*