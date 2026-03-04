# Quick Start Guide

## Prerequisites

- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- GitHub account with Actions enabled
- Git

## 5-Minute Setup

### Step 1: Clone and Install

```bash
# Navigate to the project
cd Exercise_3_CI_CD_Optimization

# Install dependencies
make install

# Or manually:
npm install
pip install -r requirements.txt
```

### Step 2: Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your values
nano .env
```

### Step 3: Run Tests Locally

```bash
# Run all tests
make test

# Or individually:
npm test
pytest
```

### Step 4: Build Docker Images

```bash
# Build images
make docker-build

# Or manually:
docker build -f docker/Dockerfile.api -t myapp-api .
docker build -f docker/Dockerfile.worker -t myapp-worker .
```

### Step 5: Start Services

```bash
# Start with Docker Compose
make docker-run

# Or manually:
docker-compose up -d
```

### Step 6: Verify Health

```bash
# Run health checks
make health-check

# Or manually:
curl http://localhost:3000/health
curl http://localhost:3000/health/ready
curl http://localhost:3000/health/live
```

## GitHub Actions Setup

### Step 1: Configure Secrets

Go to your GitHub repository → Settings → Secrets and add:

```bash
# Required secrets
DOCKER_USERNAME=your-username
DOCKER_PASSWORD=your-password
SNYK_TOKEN=your-snyk-token
SLACK_WEBHOOK_URL=your-webhook-url

# Optional secrets
DEPLOY_SSH_KEY=your-ssh-key
DATABASE_URL=your-database-url
```

### Step 2: Enable Workflows

1. Go to Actions tab
2. Enable workflows
3. Push to trigger:

```bash
git add .
git commit -m "Initial setup"
git push origin main
```

### Step 3: Monitor Pipeline

1. Go to Actions tab
2. Watch workflow execution
3. Review results

## Monitoring Setup

### Step 1: Start Monitoring Stack

```bash
# Start Prometheus, Grafana, Alertmanager
docker-compose -f docker-compose.monitoring.yml up -d
```

### Step 2: Access Dashboards

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **Alertmanager**: http://localhost:9093

### Step 3: Import Grafana Dashboard

1. Open Grafana
2. Go to Dashboards → Import
3. Upload `monitoring/dashboards/grafana-dashboard.json`
4. Select Prometheus data source
5. Import

## Testing the Pipeline

### Test Baseline Workflow

```bash
# Trigger baseline workflow
git checkout -b test-baseline
git push origin test-baseline
```

Expected time: ~12 minutes

### Test Optimized Workflow

```bash
# Trigger optimized workflow
git checkout -b test-optimized
git push origin test-optimized
```

Expected time: ~6 minutes (50% faster!)

## Testing Blue-Green Deployment

### Step 1: Deploy Blue (Current)

```bash
# Start Blue environment
docker-compose up -d
```

### Step 2: Deploy Green (New Version)

```bash
# Set new version
export VERSION=1.1.0

# Deploy Green
./deployment/blue-green/deploy.sh
```

### Step 3: Shift Traffic

```bash
# Shift 10% traffic to Green
./deployment/blue-green/shift-traffic.sh 10

# Monitor for 5 minutes
./deployment/blue-green/monitor.sh 300

# Switch 100% to Green
./deployment/blue-green/shift-traffic.sh 100
```

### Step 4: Test Rollback

```bash
# Trigger rollback
./deployment/rollback/rollback.sh
```

## Common Commands

### Development

```bash
# Start development server
npm run dev

# Run tests in watch mode
npm run test:watch
pytest --watch

# Run linting
make lint
```

### Docker

```bash
# Build images
make docker-build

# Start containers
make docker-run

# View logs
docker-compose logs -f

# Stop containers
docker-compose down
```

### Deployment

```bash
# Deploy to production
make deploy

# Run health checks
make health-check

# Rollback deployment
./deployment/rollback/rollback.sh
```

### Monitoring

```bash
# View metrics
curl http://localhost:3000/metrics

# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# Test alert
curl -X POST http://localhost:9093/api/v1/alerts
```

## Troubleshooting

### Issue: Tests failing

```bash
# Check test output
npm test -- --verbose
pytest -v

# Check dependencies
npm install
pip install -r requirements.txt
```

### Issue: Docker build failing

```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -f docker/Dockerfile.api -t myapp-api .
```

### Issue: Health checks failing

```bash
# Check container logs
docker logs api-blue

# Check container status
docker ps

# Restart containers
docker-compose restart
```

### Issue: Monitoring not working

```bash
# Check Prometheus targets
curl http://localhost:9090/api/v1/targets

# Check application metrics endpoint
curl http://localhost:3000/metrics

# Restart monitoring stack
docker-compose -f docker-compose.monitoring.yml restart
```

## Next Steps

1. **Review Documentation**
   - [Performance Analysis](docs/PERFORMANCE_ANALYSIS.md)
   - [Optimization Guide](docs/OPTIMIZATION_GUIDE.md)
   - [Security Setup](docs/SECURITY_SETUP.md)
   - [Deployment Guide](docs/DEPLOYMENT_GUIDE.md)
   - [Monitoring Setup](docs/MONITORING_SETUP.md)

2. **Customize Workflows**
   - Edit `.github/workflows/optimized.yml`
   - Add custom jobs
   - Configure notifications

3. **Set Up Monitoring**
   - Configure alerts
   - Create custom dashboards
   - Set up notifications

4. **Deploy to Production**
   - Configure production secrets
   - Test deployment process
   - Monitor metrics

## Support

- **Documentation**: See `docs/` folder
- **Issues**: Check GitHub Issues
- **Questions**: Review README.md

## Quick Reference

### Useful URLs

- Application: http://localhost:3000
- Health: http://localhost:3000/health
- Metrics: http://localhost:3000/metrics
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001
- Alertmanager: http://localhost:9093

### Key Files

- Workflows: `.github/workflows/`
- Application: `src/`
- Tests: `tests/`
- Deployment: `deployment/`
- Monitoring: `monitoring/`
- Docker: `docker/`

### Important Commands

```bash
make help          # Show all commands
make install       # Install dependencies
make test          # Run tests
make docker-build  # Build Docker images
make docker-run    # Start containers
make deploy        # Deploy to production
make health-check  # Run health checks
make clean         # Clean artifacts
```

---

**Ready to optimize your CI/CD pipeline? Let's go! 🚀**
