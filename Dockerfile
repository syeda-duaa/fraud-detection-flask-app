# Step 1: Use an official Python image as the base
FROM python:3.10-slim

# Step 2: Set the directory inside the container where your app will live
WORKDIR /app

# Step 3: Copy the requirements file first (this makes building faster)
COPY requirements.txt .

# Step 4: Install the libraries listed in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Step 5: Copy all your project files into the container
COPY . .

# Step 6: Tell Docker which port the app runs on (Hugging Face uses 7860)
EXPOSE 7860

# Step 7: The command to start your app using Gunicorn (a production-grade server)
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:7860"]