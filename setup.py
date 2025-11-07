"""
Setup script for TeleCloner
"""

from setuptools import setup, find_packages
import os

# Read README file
with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

# Read requirements
with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="telecloner",
    version="2.0.0",
    author="TeleCloner Team",
    author_email="contact@telecloner.dev",
    description="Advanced Telegram Media Cloning Bot with visual progress tracking",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/telecloner",
    project_urls={
        "Bug Tracker": "https://github.com/yourusername/telecloner/issues",
        "Documentation": "https://github.com/yourusername/telecloner/wiki",
        "Source Code": "https://github.com/yourusername/telecloner",
    },
    packages=find_packages(exclude=["tests", "tests.*"]),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Communications :: Chat",
        "Topic :: Internet",
        "Topic :: Multimedia :: Video",
        "Topic :: Multimedia :: Graphics",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "mypy>=1.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
        ],
        "docs": [
            "sphinx>=5.0.0",
            "sphinx-rtd-theme>=1.2.0",
        ],
        "enhanced": [
            "Pillow>=9.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "telecloner=telecloner.bot_new:main",
        ],
    },
    include_package_data=True,
    package_data={
        "telecloner": [
            "*.md",
            "*.txt",
            "*.json",
        ],
    },
    keywords=[
        "telegram",
        "bot",
        "media",
        "download",
        "upload",
        "clone",
        "compression",
        "progress",
        "telethon",
        "video",
        "image",
    ],
    zip_safe=False,
)