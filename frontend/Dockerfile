FROM node:20-alpine

WORKDIR /app

# Install dependencies based on the preferred package manager
COPY package.json package-lock.json* ./
RUN npm ci

COPY . .

# Next.js telemetry
ENV NEXT_TELEMETRY_DISABLED 1

# Ensure you can build it. We might need some ENV vars here for public vars if any.
ENV SKIP_ENV_VALIDATION=1
RUN npm run build

EXPOSE 3000
ENV PORT 3000
ENV HOSTNAME "0.0.0.0"

CMD ["npm", "start"]
