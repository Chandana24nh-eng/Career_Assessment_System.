# Career Assessment System - Setup Checklist

## Prerequisites
- [ ] Python 3.8+
- [ ] Node.js 16+
- [ ] Docker and Docker Compose
- [ ] PostgreSQL client (psql)
- [ ] Git

## Backend Setup

### 1. Environment Configuration
- [ ] Copy `.env.example` to `.env` and configure values
- [ ] Update database credentials if needed
- [ ] Set secret keys for production

### 2. Dependencies Installation
- [ ] Install Python dependencies: `pip install -r backend/requirements.txt`
- [ ] Install additional services: `pip install psycopg2-binary sqlalchemy redis`

### 3. Database Setup
- [ ] Start PostgreSQL and Redis: `docker-compose up -d`
- [ ] Wait for services to be ready (check with `docker-compose ps`)
- [ ] Initialize database tables: `cd backend && python init_db.py`
- [ ] Seed questions: `python seed_questions.py`

### 4. Services Verification
- [ ] Test database connection: Check logs for successful connection
- [ ] Test Redis connection: Check logs for successful connection
- [ ] Verify tables created: Connect to PostgreSQL and check schema

## Frontend Setup

### 1. Dependencies Installation
- [ ] Install frontend dependencies: `cd frontend && npm install`
- [ ] Install Monaco editor: `npm install @monaco-editor/react`

### 2. Configuration
- [ ] Update API endpoints in frontend configuration
- [ ] Set environment variables if needed

## Starting the System

### 1. Start Infrastructure
- [ ] Start databases: `docker-compose up -d`

### 2. Start Backend
- [ ] Navigate to backend: `cd backend`
- [ ] Start Flask server: `python main.py`

### 3. Start Frontend
- [ ] Navigate to frontend: `cd frontend`
- [ ] Start development server: `npm run dev`

## Testing the System

### 1. API Testing
- [ ] Test interview start endpoint: `POST /api/interview/start`
- [ ] Test question retrieval: `GET /api/interview/question/{session_id}`
- [ ] Test answer submission: `POST /api/interview/submit`
- [ ] Test evaluation: `POST /api/interview/evaluate/{session_id}/{round}`
- [ ] Test results: `GET /api/interview/results/{session_id}`

### 2. Frontend Testing
- [ ] Access interview instructions page
- [ ] Start a new interview session
- [ ] Navigate through interview rounds
- [ ] Submit answers and receive feedback
- [ ] View final results and recommendations

## Production Considerations

### 1. Security
- [ ] Change default passwords in `.env`
- [ ] Use HTTPS in production
- [ ] Implement proper authentication
- [ ] Add rate limiting
- [ ] Set up firewall rules

### 2. Performance
- [ ] Configure connection pooling
- [ ] Set up database indexes
- [ ] Implement caching where appropriate
- [ ] Monitor resource usage

### 3. Monitoring
- [ ] Set up logging
- [ ] Implement health checks
- [ ] Add application monitoring
- [ ] Configure alerting

### 4. Backup and Recovery
- [ ] Set up database backups
- [ ] Implement disaster recovery plan
- [ ] Test backup restoration procedures

## Troubleshooting

### Common Issues
1. **Database Connection Failed**
   - Check if PostgreSQL is running
   - Verify credentials in `.env`
   - Check firewall settings

2. **Redis Connection Failed**
   - Check if Redis is running
   - Verify Redis configuration

3. **Missing Dependencies**
   - Run `pip install -r requirements.txt`
   - Install system dependencies if needed

4. **Port Conflicts**
   - Change ports in configuration files
   - Stop conflicting services

### Logs and Debugging
- [ ] Check Docker logs: `docker-compose logs`
- [ ] Check application logs in backend
- [ ] Enable debug mode for development
- [ ] Use database query logs for troubleshooting