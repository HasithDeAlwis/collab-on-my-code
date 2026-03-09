FROM postgres:16-alpine

# Install additional packages for enhanced functionality
RUN apk add --no-cache \
    postgresql-contrib \
    curl \
    bash

# Set environment variables
ENV POSTGRES_DB=app_development
ENV POSTGRES_USER=postgres
ENV POSTGRES_PASSWORD=postgres

# Expose the PostgreSQL port
EXPOSE 5432

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=5 \
  CMD pg_isready -U $POSTGRES_USER -d $POSTGRES_DB
