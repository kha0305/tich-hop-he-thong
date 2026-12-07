<!-- Nguồn trong zip: services/ai-service/Dockerfile -->

```dockerfile
FROM node:22-alpine
WORKDIR /app
COPY package.json ./
RUN npm install --omit=dev
COPY server.js ./
EXPOSE 3005
CMD ["node", "server.js"]
```
