# Use slim Python 3.10 image
FROM python:3.10.12-slim

# Set Flask environment variables
ENV FLASK_ENV=development
ENV FLASK_APP=calculators.py
ENV FLASK_DEBUG=1

WORKDIR /app
RUN mkdir /uwsgi_log

# Copy project files
COPY . /app

# Install system dependencies for building packages (numpy, scipy, uwsgi)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gfortran \
    python3-dev \
    libatlas-base-dev \
    libopenblas-dev \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip, setuptools, wheel
RUN pip install --upgrade pip setuptools wheel

# Install prebuilt wheels for numpy/scipy to avoid build errors
RUN pip install numpy==1.25.2 scipy==1.11.1

# Install Flask, Jinja2, MarkupSafe compatible versions
RUN pip install Flask>=2.2.5 Jinja2>=3.1.2 MarkupSafe>=2.1.2

# Install remaining dependencies from requirements.txt excluding numpy/scipy/Flask/Jinja2/MarkupSafe
RUN pip install --use-pep517 --no-build-isolation $(grep -vE "numpy|scipy|Flask|Jinja2|MarkupSafe" requirements.txt)

# Install uwsgi if needed
RUN apt-get update && apt-get install -y uwsgi \
    && rm -rf /var/lib/apt/lists/*

# Expose Flask port
EXPOSE 5000

# Run the Flask app
CMD ["flask", "run", "--host=0.0.0.0"]
