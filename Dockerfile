# DeShade AI: the web app and its server in one image (CPU only, no GPU needed).
#   docker build -t deshadeai .
#   docker run -p 5000:5000 deshadeai        then open http://localhost:5000

# 1. Build the web version of the Expo app.
FROM node:18-bookworm-slim AS web
WORKDIR /app
ENV CI=1
COPY package.json ./
RUN npm install --no-audit --no-fund
COPY App.js app.json babel.config.js config.js ./
COPY components ./components
COPY assets ./assets
RUN npx expo export --platform web

# 2. The server: Flask + ONNX Runtime, serving the API and the web build.
FROM python:3.11-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app/server
COPY server/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY server/app.py server/filters.py ./
COPY server/deshade ./deshade
COPY server/weights ./weights
COPY --from=web /app/dist /app/dist
RUN useradd --create-home deshade
USER deshade
EXPOSE 5000
CMD ["python", "app.py", "--host", "0.0.0.0", "--port", "5000"]
