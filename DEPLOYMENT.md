# Deployment Guide: Todo AI Chatbot

**Feature**: Todo AI Chatbot (Phase III)
**Last Updated**: 2026-02-05

This guide covers deploying the Todo AI Chatbot to production.

---

## Quick Deploy with Docker Compose

### Prerequisites
- Docker & Docker Compose installed
- OpenAI API key
- Database credentials (or use included PostgreSQL container)

### Steps

1. **Clone and configure**:
```bash
git clone <repo>
cd <repo>
git checkout 001-todo-ai-chatbot
```

2. **Create .env file**:
```bash
cp .env.example .env
```

Edit `.env`:
```env
DATABASE_URL=postgresql://todo_user:todo_pass@db:5432/todo_db
OPENAI_API_KEY=sk-proj-your-key-here
JWT_SECRET=your-production-secret-min-32-chars
```

3. **Start all services**:
```bash
docker-compose up -d
```

4. **Verify deployment**:
```bash
# Check health
curl http://localhost:8000/api/v1/health

# Check database connectivity
curl http://localhost:8000/api/v1/health/db
```

5. **Access application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000/docs

---

## Production Deployment (Cloud)

### Option 1: Neon + Vercel + Railway

**Database** (Neon):
1. Create Neon project at https://neon.tech
2. Copy connection string (postgresql://...)
3. Add to environment variables

**Backend** (Railway):
```bash
# Install Railway CLI
npm install -g @railway/cli

# Login and init
railway login
railway init

# Set environment variables
railway variables set DATABASE_URL="postgresql+asyncpg://..."
railway variables set OPENAI_API_KEY="sk-proj-..."
railway variables set JWT_SECRET="..."

# Deploy
railway up
```

**Frontend** (Vercel):
```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd frontend
vercel --prod

# Set environment variable
vercel env add NEXT_PUBLIC_API_URL
# Enter: https://your-backend.railway.app/api/v1
```

### Option 2: AWS (ECS + RDS)

1. **Setup RDS PostgreSQL**:
```bash
aws rds create-db-instance \
  --db-instance-identifier todo-ai-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 16.1 \
  --master-username admin \
  --master-user-password <password> \
  --allocated-storage 20
```

2. **Build and push Docker images**:
```bash
# Backend
docker build -t todo-ai-backend:latest ./backend
docker tag todo-ai-backend:latest <ecr-repo>/todo-ai-backend:latest
docker push <ecr-repo>/todo-ai-backend:latest

# Frontend
docker build -t todo-ai-frontend:latest ./frontend
docker tag todo-ai-frontend:latest <ecr-repo>/todo-ai-frontend:latest
docker push <ecr-repo>/todo-ai-frontend:latest
```

3. **Create ECS task definitions** and deploy to Fargate.

### Option 3: Google Cloud Run

```bash
# Backend
gcloud run deploy todo-ai-backend \
  --source ./backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars DATABASE_URL="...",OPENAI_API_KEY="...",JWT_SECRET="..."

# Frontend
gcloud run deploy todo-ai-frontend \
  --source ./frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars NEXT_PUBLIC_API_URL="https://todo-ai-backend-xxx.run.app/api/v1"
```

---

## Environment Variables (Production)

### Required

**Backend**:
```env
DATABASE_URL=postgresql+asyncpg://user:pass@host/db?sslmode=require
OPENAI_API_KEY=sk-proj-...
JWT_SECRET=<32+ char random string>
APP_ENV=production
LOG_LEVEL=INFO
RATE_LIMIT_PER_MINUTE=60
```

**Frontend**:
```env
NEXT_PUBLIC_API_URL=https://your-backend-domain.com/api/v1
```

### Security Best Practices

1. **JWT_SECRET**: Generate with `openssl rand -hex 32`
2. **DATABASE_URL**: Use SSL mode (`?sslmode=require`)
3. **OPENAI_API_KEY**: Store in secrets manager (AWS Secrets Manager, GCP Secret Manager)
4. **CORS_ORIGINS**: Restrict to your frontend domain only

---

## Database Migration

Run migrations before starting the app:

```bash
cd backend
alembic upgrade head
```

For Docker:
```dockerfile
CMD ["sh", "-c", "alembic upgrade head && uvicorn src.main:app --host 0.0.0.0 --port 8000"]
```

---

## Monitoring & Observability

### Health Checks

**Liveness**: `GET /api/v1/health`
```json
{"status": "healthy", "service": "todo-ai-chat", "version": "1.0.0"}
```

**Readiness**: `GET /api/v1/health/db`
```json
{"status": "healthy", "database": "connected"}
```

### Logging

Logs are written to stdout in structured format:
```
2026-02-05 19:45:00 - todo_ai_chat - INFO - Chat request | user_id=user_123 | conv_id=550e8400 | message='Add task...'
```

**Log aggregation**:
- CloudWatch (AWS)
- Cloud Logging (GCP)
- Datadog / New Relic (third-party)

### Metrics to Monitor

- **Request rate**: Requests per second to /api/v1/chat
- **Response time**: p50, p95, p99 latencies
- **Error rate**: 4xx and 5xx responses
- **OpenAI API calls**: Cost and latency tracking
- **Database connections**: Active connections, query time
- **Rate limit hits**: 429 responses per user

---

## Scaling

### Horizontal Scaling

Backend is **stateless** - scale by adding instances:

**Docker Compose** (load balancer needed):
```yaml
backend:
  deploy:
    replicas: 3
```

**Kubernetes** (Phase IV):
```yaml
apiVersion: apps/v1
kind: Deployment
spec:
  replicas: 3
```

### Database Scaling

**Neon PostgreSQL**:
- Autoscaling built-in
- Connection pooling automatic
- Read replicas for analytics

**Self-hosted**:
- Use connection pooling (PgBouncer)
- Read replicas for load distribution
- Vertical scaling for primary (CPU/RAM)

### Rate Limiting

Current: 60 requests/minute per user

Adjust based on usage:
```env
RATE_LIMIT_PER_MINUTE=120  # Increase for higher traffic
```

---

## Backup & Recovery

### Database Backups

**Neon**: Automatic daily backups (restore via dashboard)

**Self-hosted**:
```bash
# Backup
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# Restore
psql $DATABASE_URL < backup_20260205.sql
```

### Conversation Data Export

Users can request data export (GDPR compliance):

```python
# TODO: Add endpoint GET /api/v1/export
# Returns all conversations and messages for user_id
```

---

## Security Checklist

Before going to production:

- [ ] JWT_SECRET is random and 32+ characters
- [ ] DATABASE_URL uses SSL (`?sslmode=require`)
- [ ] OpenAI API key stored in secrets manager (not .env file)
- [ ] CORS origins restricted to frontend domain only
- [ ] Rate limiting enabled and tested
- [ ] User input sanitization verified (SQLModel handles this)
- [ ] HTTPS enabled (use reverse proxy like Nginx, or platform SSL)
- [ ] Database credentials rotated regularly
- [ ] Application logs don't contain sensitive data
- [ ] Error messages don't expose internal details

---

## Rollback Plan

If deployment fails:

1. **Revert backend**:
```bash
railway rollback  # Or platform-specific command
```

2. **Revert database migration**:
```bash
alembic downgrade -1
```

3. **Verify frontend**:
```bash
curl https://your-frontend.vercel.app
```

---

## Cost Estimation

**Monthly costs** (approximate):

| Service | Provider | Cost |
|---------|----------|------|
| Database (1GB) | Neon | Free tier / $19 |
| Backend compute | Railway | $5 |
| Frontend hosting | Vercel | Free tier / $20 |
| OpenAI API | OpenAI | $10-50 (varies by usage) |
| **Total** | | **$15-95/month** |

**OpenAI cost optimization**:
- Use gpt-3.5-turbo for simple tasks (cheaper)
- Cache assistant responses
- Limit conversation history to 50 messages
- Monitor token usage

---

## Production Checklist

Before launch:

- [ ] All environment variables configured
- [ ] Database migrations applied
- [ ] SSL/HTTPS enabled
- [ ] CORS configured for production domain
- [ ] Rate limiting tested
- [ ] Health checks passing
- [ ] Logs aggregation configured
- [ ] Monitoring/alerts setup
- [ ] Backup strategy in place
- [ ] Rollback plan documented
- [ ] Security review completed
- [ ] Load testing performed (100+ concurrent users)
- [ ] Error handling tested (all 4xx/5xx scenarios)
- [ ] Phase II task service integrated
- [ ] End-to-end tests passing

---

## Support

For deployment issues:
- Check logs: `docker-compose logs -f backend`
- Test health: `curl http://localhost:8000/api/v1/health/db`
- Verify database: `psql $DATABASE_URL -c "\dt"`
- Check OpenAI: `curl https://api.openai.com/v1/models` with your key

---

**Deployment Ready**: Follow checklist above for production launch. 🚀
