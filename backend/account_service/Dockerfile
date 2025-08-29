FROM python:3.10-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy service code
COPY . .

# Copy shared folder from project root
COPY shared ./shared

EXPOSE 5001

CMD ["python", "app.py"]
