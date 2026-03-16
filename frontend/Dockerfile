FROM node:22-alpine AS builder
WORKDIR /app
COPY package*.json .
RUN npm cache clean --force
RUN npm config set registry https://registry.npmjs.org/
# RUN npm install -g npm@latest
RUN npm ci 
COPY . .
RUN npm run build
RUN npm prune --production

FROM node:22-alpine
WORKDIR /app
COPY --from=builder /app/build build/
COPY --from=builder /app/node_modules node_modules/
COPY package.json .
EXPOSE 3000
ENV NODE_ENV=production
CMD [ "node", "build" ]