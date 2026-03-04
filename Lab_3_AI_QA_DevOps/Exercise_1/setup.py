from setuptools import setup, find_packages

setup(
    name="checkout",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "pytest==8.4.2",
    ],
    python_requires=">=3.10",
)
