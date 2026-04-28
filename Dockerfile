# Use an official Python version
FROM python:3.11-slim

# Set the folder inside the container where your code lives
WORKDIR /app

# Copy your requirements and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your code
COPY . .

# The command to start your Python app
CMD ["python", "main.py"]