FROM python:3.13-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HAI_DB_PATH=/data/hai.db PORT=8080
RUN pip install --no-cache-dir 'gunicorn>=23,<25' && groupadd -g 10001 hai && useradd -u 10001 -g hai -M hai && mkdir /data && chown hai:hai /data
COPY hai.py app.py wsgi.py cognition.py interests.py career_detail.py future_routes.py growth.py skill_quest.py learning_path.py career_coach.py integrations.py multiuser.py video_rescue.py dynamic_learning.py assistant.py ./
COPY brand.svg ./
COPY microvideos/ ./microvideos/
USER 10001:10001
EXPOSE 8080
CMD ["sh","-c","exec gunicorn --workers 1 --threads 4 --bind 0.0.0.0:${PORT} --timeout 60 wsgi:application"]
