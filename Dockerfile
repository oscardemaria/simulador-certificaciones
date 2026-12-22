FROM public.ecr.aws/docker/library/python:3.12-slim
WORKDIR /srv/simulador
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY server.py actualizar.py actualizar.json ./
COPY tools ./tools
COPY app ./app
RUN useradd -r -u 10001 sim && chown -R sim /srv/simulador
USER sim
ENV HOST=0.0.0.0 PORT=8080
EXPOSE 8080
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/')" || exit 1
CMD ["python", "server.py"]
