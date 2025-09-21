FROM python:3.10-slim

WORKDIR /app

# Install Jinja2
RUN pip install Jinja2

# Copy application files
COPY . .

# Create storage directory
RUN mkdir -p storage

# Expose port
EXPOSE 3000

# Run application
CMD ["python", "main.py"]