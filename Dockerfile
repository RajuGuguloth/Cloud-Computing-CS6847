# Step 1: Use an official Python runtime as a parent image
FROM python:3.9-slim

# Step 2: Set the working directory inside the container
WORKDIR /app

# Step 3: Copy the dependencies file and install them
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Step 4: Copy the application code into the container
COPY server.py .

# Step 5: Expose the port the app runs on
EXPOSE 5001

# Step 6: Define the command to run the application's development server
CMD ["python", "server.py"]