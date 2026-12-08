FROM docker.io/library/node:22-alpine AS base
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1

FROM base AS dev
COPY package*.json .npmrc ./
RUN npm ci --no-audit --no-fund
COPY --chown=node:node . .
RUN mkdir -p /app/.next && chown -R node:node /app
USER node
EXPOSE 3010
CMD ["npm", "run", "dev", "--", "-H", "0.0.0.0", "-p", "3010"]

FROM base AS deps
COPY package*.json .npmrc ./
RUN npm ci --no-audit --no-fund

FROM base AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

FROM base AS prod
ENV NODE_ENV=production \
    PORT=3010 \
    HOSTNAME="0.0.0.0"
COPY --from=builder --chown=node:node /app/public ./public
COPY --from=builder --chown=node:node /app/.next/standalone ./
COPY --from=builder --chown=node:node /app/.next/static ./.next/static
USER node
EXPOSE 3010
CMD ["node", "server.js"]
