FROM node:22-alpine
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
EXPOSE 5173
# Development server (Vite proxies /api to the backend). A production static build/serve image comes with deployment work.
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
