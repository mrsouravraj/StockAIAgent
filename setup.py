#!/usr/bin/env python3
"""
Setup script for StockAI Agent
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="stockai-agent",
    version="1.0.0",
    author="StockAI Agent Team",
    author_email="contact@stockai-agent.com",
    description="An intelligent stock analysis system for Indian markets",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/StockAIAgent",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Office/Business :: Financial :: Investment",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
        "dashboard": [
            "streamlit>=1.0",
            "plotly>=5.0",
        ],
        "api": [
            "fastapi>=0.68",
            "uvicorn>=0.15",
        ],
    },
    entry_points={
        "console_scripts": [
            "stockai=main:main",
            "stockai-scheduler=automation.scheduler:main",
            "stockai-dashboard=streamlit:run",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.json", "*.yaml", "*.yml"],
    },
    keywords="stock analysis, ai, machine learning, finance, investment, indian markets",
    project_urls={
        "Source": "https://github.com/yourusername/StockAIAgent",
    },
)
