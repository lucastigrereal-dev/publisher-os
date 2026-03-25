FROM node:22-alpine AS base

WORKDIR /app

FROM base AS deps
COPY package.json package-lock.json* ./
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM base AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup --system --gid 1001 worker && adduser --system --uid 1001 worker
COPY --from=deps /app/node_modules ./node_modules
COPY --from=builder --chown=worker:worker /app/dist ./dist
RUN mkdir -p whatsapp-session && chown -R worker:worker whatsapp-session
USER worker
CMD ["node", "dist/worker.js"]
