FROM node:20-alpine

WORKDIR /app

ENV NODE_ENV=development
ENV NEXT_TELEMETRY_DISABLED=1

# Ставим зависимости на этапе build (кэшируется слоями Docker).
COPY package.json package-lock.json ./
RUN npm ci

# Исходники (для build; в dev всё равно монтируем volume)
COPY . .

EXPOSE 3000

CMD ["npm", "run", "dev", "--", "--hostname", "0.0.0.0", "--port", "3000"]

