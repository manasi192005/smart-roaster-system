# ===== Frontend Dockerfile (React) =====
# Use an official Node image for building the app
FROM node:18-alpine AS builder

WORKDIR /app

# Install dependencies (package-lock ensures reproducibility)
COPY package.json package-lock.json ./
RUN npm ci --silent

# Copy source code and build
COPY . ./
RUN npm run build

# ===== Production image =====
FROM nginx:stable-alpine
# Copy the built assets into Nginx's html directory
COPY --from=builder /app/build /usr/share/nginx/html
# Expose the default Nginx port
EXPOSE 80
# Start Nginx in the foreground
CMD ["nginx", "-g", "daemon off;" ]
