FROM python:3.11-slim

WORKDIR /app

RUN pip install streamlit==1.41.0 requests==2.31.0

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
