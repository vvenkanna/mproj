# AWS Lambda Python base image
FROM public.ecr.aws/lambda/python:3.12

# Copy dependency list
COPY requirements.txt .

# Install dependencies into /var/task
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app ./app

# ✅ IMPORTANT:
# For CONTAINER Lambdas, handler uses DOT notation
# module.callable  → NOT module:callable
CMD ["app.main.handler"]
