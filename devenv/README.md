# Development Environment

This directory contains Docker setup for the development database environment.

## Quick Start

1. **Start the database:**
   ```bash
   cd devenv
   docker-compose up -d
   ```

2. **Check status:**
   ```bash
   docker-compose ps
   ```

3. **View logs:**
   ```bash
   docker-compose logs -f postgres
   ```

4. **Stop the database:**
   ```bash
   docker-compose down
   ```

5. **Reset database (removes all data):**
   ```bash
   docker-compose down -v
   docker-compose up -d
   ```

## Services

### PostgreSQL Database
- **Host:** localhost
- **Port:** 5432
- **Database:** app_development
- **Username:** postgres
- **Password:** postgres

### Adminer (Database Management UI)
- **URL:** http://localhost:8080
- **System:** PostgreSQL
- **Server:** app_postgres
- **Username:** postgres
- **Password:** postgres
- **Database:** app_development

## Connection String

For application configuration:
```
postgresql://postgres:postgres@localhost:5432/app_development
```

## Directory Structure

- `Dockerfile` - Custom PostgreSQL image with extensions
- `docker-compose.yml` - Service orchestration
- `init-scripts/` - SQL scripts that run on first startup
- `logs/` - PostgreSQL log files (mounted volume)

## Customization

- Add new initialization scripts to `init-scripts/` directory
- Modify environment variables in `docker-compose.yml`
- Add new services to `docker-compose.yml` as needed
