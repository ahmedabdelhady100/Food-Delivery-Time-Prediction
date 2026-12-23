FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY Front-End/ ./Front-End/
COPY model/ ./model/

EXPOSE 8501

CMD ["sh", "-c", "streamlit run Front-End/streamlit_app.py --server.port=${PORT:-8501} --server.address=0.0.0.0 --server.headless=true"]