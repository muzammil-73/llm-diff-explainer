# Step 1 — Start from an official Python image (slim = smaller size)
FROM python:3.11-slim

# Step 2 — Set the working directory inside the container
WORKDIR /app

# Step 3 — Copy requirements first (so Docker can cache this layer)
COPY requirements.txt .

# Step 4 — Install all packages
RUN pip install --no-cache-dir -r requirements.txt

# Step 5 — Copy the rest of the project code
COPY . .

# Step 6 — Tell Docker this app uses port 8000
EXPOSE 8000

# Step 6.5 — Create the logs directory (not copied in since it's in .dockerignore)
RUN mkdir -p logs

# Step 7 — Start the server when the container runs
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
