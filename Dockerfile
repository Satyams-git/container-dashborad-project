# Base image — slim variant is smaller than full python image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements first — Docker caches this layer
# So pip install won't re-run unless requirements.txt changes
COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the actual app
COPY app.py app.py

# Expose Flask's default port
EXPOSE 5000

# Run the app
CMD ["python", "app.py"]
