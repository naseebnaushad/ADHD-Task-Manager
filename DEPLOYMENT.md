# Deployment Guide - ADHD Task Manager

This guide covers multiple deployment options for the ADHD Task Manager application.

## 🐳 Docker Deployment (Recommended)

### Quick Start with Docker Compose

1. **Clone the repository:**
```bash
git clone <your-repo-url>
cd adhd-task-manager
```

2. **Start all services:**
```bash
docker-compose up -d
```

3. **Access the application:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8001
- MongoDB: localhost:27017

4. **Stop services:**
```bash
docker-compose down
```

### Production Docker Setup

1. **Update environment variables in docker-compose.yml:**
```yaml
environment:
  - MONGO_URL=mongodb://admin:your-secure-password@mongodb:27017/adhd_task_manager_prod?authSource=admin
  - DB_NAME=adhd_task_manager_prod
  - CORS_ORIGINS=https://yourdomain.com
```

2. **Build and deploy:**
```bash
docker-compose -f docker-compose.prod.yml up -d
```

## 🌐 Cloud Deployments

### Vercel (Frontend Only)

1. **Install Vercel CLI:**
```bash
npm i -g vercel
```

2. **Deploy frontend:**
```bash
cd frontend
vercel --prod
```

3. **Set environment variables in Vercel dashboard:**
```
REACT_APP_BACKEND_URL=https://your-backend-url.com
```

### Heroku (Full Stack)

#### Backend Deployment

1. **Create Heroku app:**
```bash
heroku create adhd-task-manager-api
```

2. **Set environment variables:**
```bash
heroku config:set MONGO_URL="your-mongodb-atlas-url"
heroku config:set DB_NAME="adhd_task_manager_prod"
heroku config:set CORS_ORIGINS="https://your-frontend-url.com"
```

3. **Deploy:**
```bash
git subtree push --prefix backend heroku main
```

#### Frontend Deployment

1. **Create another Heroku app:**
```bash
heroku create adhd-task-manager-app
```

2. **Set buildpack:**
```bash
heroku buildpacks:set mars/create-react-app
```

3. **Set environment variables:**
```bash
heroku config:set REACT_APP_BACKEND_URL="https://adhd-task-manager-api.herokuapp.com"
```

4. **Deploy:**
```bash
git subtree push --prefix frontend heroku main
```

### DigitalOcean App Platform

1. **Create App Spec file (app.yaml):**
```yaml
name: adhd-task-manager
services:
- name: backend
  source_dir: /backend
  github:
    repo: your-username/adhd-task-manager
    branch: main
  run_command: uvicorn server:app --host 0.0.0.0 --port 8080
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: MONGO_URL
    value: your-mongodb-url
  - key: DB_NAME
    value: adhd_task_manager_prod
  - key: CORS_ORIGINS
    value: https://your-app-url.ondigitalocean.app

- name: frontend
  source_dir: /frontend
  github:
    repo: your-username/adhd-task-manager
    branch: main
  build_command: yarn build
  run_command: yarn start
  environment_slug: node-js
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: REACT_APP_BACKEND_URL
    value: https://backend-url.ondigitalocean.app

databases:
- name: mongodb
  engine: MONGODB
  version: "5"
```

2. **Deploy using CLI:**
```bash
doctl apps create --spec app.yaml
```

### Railway

1. **Connect GitHub repository**
2. **Deploy backend:**
   - Set start command: `uvicorn server:app --host 0.0.0.0 --port $PORT`
   - Add environment variables
3. **Deploy frontend:**
   - Set build command: `yarn build`
   - Set start command: `yarn start`
   - Add environment variables

## 🗄️ Database Deployment

### MongoDB Atlas (Recommended)

1. **Create cluster at MongoDB Atlas**
2. **Get connection string:**
```
mongodb+srv://<username>:<password>@cluster0.xxxxx.mongodb.net/<dbname>?retryWrites=true&w=majority
```

3. **Update environment variables:**
```bash
MONGO_URL="mongodb+srv://username:password@cluster0.xxxxx.mongodb.net/adhd_task_manager_prod?retryWrites=true&w=majority"
```

### Self-hosted MongoDB

1. **Install MongoDB:**
```bash
# Ubuntu/Debian
sudo apt-get install -y mongodb

# macOS
brew install mongodb-community
```

2. **Start MongoDB:**
```bash
sudo systemctl start mongod
```

3. **Configure in environment:**
```bash
MONGO_URL="mongodb://localhost:27017"
```

## 🔒 Production Security

### Environment Variables

**Never commit these to version control:**

```bash
# Backend .env
MONGO_URL="your-secure-mongodb-url"
DB_NAME="adhd_task_manager_prod"
CORS_ORIGINS="https://yourdomain.com"
SECRET_KEY="your-secret-key-here"

# Frontend .env
REACT_APP_BACKEND_URL="https://api.yourdomain.com"
```

### HTTPS Configuration

1. **Use a reverse proxy (Nginx):**
```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    location /api {
        proxy_pass http://localhost:8001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

2. **Obtain SSL certificate:**
```bash
# Using Let's Encrypt
sudo certbot --nginx -d yourdomain.com
```

### Database Security

1. **Enable authentication in MongoDB:**
```javascript
// Connect to MongoDB
use admin

// Create admin user
db.createUser({
  user: "admin",
  pwd: "secure-password",
  roles: ["userAdminAnyDatabase", "dbAdminAnyDatabase", "readWriteAnyDatabase"]
})
```

2. **Update connection string with authentication:**
```bash
MONGO_URL="mongodb://admin:secure-password@localhost:27017/adhd_task_manager_prod?authSource=admin"
```

## 📊 Monitoring & Logging

### Application Monitoring

1. **Add health check endpoint:**
```python
@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow()}
```

2. **Monitor with tools like:**
- **Uptime Robot** for basic uptime monitoring
- **New Relic** for application performance
- **Sentry** for error tracking

### Log Management

1. **Configure structured logging:**
```python
import logging
import json

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_entry = {
            "timestamp": self.formatTime(record, self.datefmt),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module
        }
        return json.dumps(log_entry)

# Configure logger
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger = logging.getLogger()
logger.addHandler(handler)
logger.setLevel(logging.INFO)
```

## 🚀 CI/CD Pipeline

### GitHub Actions

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy ADHD Task Manager

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    
    - name: Setup Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    
    - name: Install backend dependencies
      run: |
        cd backend
        pip install -r requirements.txt
    
    - name: Setup Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'
    
    - name: Install frontend dependencies
      run: |
        cd frontend
        yarn install
    
    - name: Run tests
      run: |
        cd backend
        python -m pytest
        cd ../frontend
        yarn test --watchAll=false

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    
    steps:
    - uses: actions/checkout@v3
    
    - name: Deploy to production
      run: |
        # Add your deployment commands here
        echo "Deploying to production..."
```

## 🔧 Performance Optimization

### Frontend Optimization

1. **Build optimization:**
```bash
# Build for production
yarn build

# Analyze bundle size
yarn add --dev webpack-bundle-analyzer
yarn build && npx webpack-bundle-analyzer build/static/js/*.js
```

2. **Enable gzip compression in Nginx:**
```nginx
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types
    text/plain
    text/css
    text/xml
    text/javascript
    application/javascript
    application/xml+rss
    application/json;
```

### Backend Optimization

1. **Database indexing:**
```javascript
// Create indexes for frequently queried fields
db.sessions.createIndex({ "created_at": -1 })
db.tasks.createIndex({ "session_id": 1 })
db.time_entries.createIndex({ "session_id": 1, "task_id": 1 })
```

2. **Connection pooling:**
```python
# Configure MongoDB connection pool
client = AsyncIOMotorClient(
    mongo_url,
    maxPoolSize=10,
    minPoolSize=1,
    maxIdleTimeMS=30000,
    serverSelectionTimeoutMS=5000
)
```

## 🔄 Backup & Recovery

### Database Backup

1. **Automated backups:**
```bash
#!/bin/bash
# backup-mongodb.sh
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups/mongodb"
mkdir -p $BACKUP_DIR

mongodump --uri="$MONGO_URL" --out="$BACKUP_DIR/backup_$DATE"
tar -czf "$BACKUP_DIR/backup_$DATE.tar.gz" -C "$BACKUP_DIR" "backup_$DATE"
rm -rf "$BACKUP_DIR/backup_$DATE"

# Keep only last 7 days of backups
find $BACKUP_DIR -name "backup_*.tar.gz" -mtime +7 -delete
```

2. **Schedule with cron:**
```bash
# Run daily at 2 AM
0 2 * * * /path/to/backup-mongodb.sh
```

### Application Recovery

1. **Database restore:**
```bash
mongorestore --uri="$MONGO_URL" --drop /path/to/backup
```

2. **Application rollback:**
```bash
# Rollback to previous Docker image
docker-compose down
docker-compose pull
docker-compose up -d
```

## 📈 Scaling Considerations

### Horizontal Scaling

1. **Load balancer configuration (Nginx):**
```nginx
upstream backend {
    server backend1:8001;
    server backend2:8001;
    server backend3:8001;
}

upstream frontend {
    server frontend1:3000;
    server frontend2:3000;
}
```

2. **Docker Swarm scaling:**
```bash
docker service scale adhd-task-manager_backend=3
docker service scale adhd-task-manager_frontend=2
```

### Database Scaling

1. **MongoDB replica set:**
```javascript
rs.initiate({
  _id: "rs0",
  members: [
    { _id: 0, host: "mongo1:27017" },
    { _id: 1, host: "mongo2:27017" },
    { _id: 2, host: "mongo3:27017" }
  ]
})
```

2. **Connection string for replica set:**
```bash
MONGO_URL="mongodb://mongo1:27017,mongo2:27017,mongo3:27017/adhd_task_manager_prod?replicaSet=rs0"
```

---

Choose the deployment method that best fits your needs and infrastructure. Docker Compose is recommended for development and small-scale production deployments, while cloud platforms are better for larger scale deployments.