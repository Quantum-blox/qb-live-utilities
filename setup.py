from setuptools import setup,find_packages
setup(
    name = 'vqt_utils',
    version = '1.0.0',
    author = 'Hari,Sankar',
    author_email = 'admin@volquantindia.com',
    description = 'A package template',
    long_description = 'file: README.md',
    long_description_content_type = 'text/markdown',
    url = 'https://github.com/alod83/package_template',
    project_urls ={
        'Bug Tracker' :'https://github.com/alod83/package_template/issues'
        },
    classifiers =[ 
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    packages = find_packages(),
    python_requires= '>=3.6',
    install_requires =[
        'numpy',
        'kiteconnect',
        'selenium',
        'pyotp',
        'psycopg2',
        'kafka-python',
        'telegram',
    ],
    )