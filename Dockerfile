FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port (as requested)
EXPOSE 1309

# Define environment variable for port (optional, used in app if updated)
ENV PORT=1309

# Run the application
# We need to update run_server to respect the PORT env or hardcode it.
CMD ["python", "main.py"]
