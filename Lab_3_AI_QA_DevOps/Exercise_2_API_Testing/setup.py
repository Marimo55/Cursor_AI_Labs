from setuptools import setup, find_packages

setup(
    name="api-test-suite",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pytest==8.4.2",
        "pytest-asyncio==0.25.2",
        "requests==2.32.3",
        "flask==3.1.0",
        "pyjwt==2.10.1",
        "faker==34.0.0",
    ],
    python_requires=">=3.10",
)
