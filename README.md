# Flask Backend API with Authentication & Authorization

A secure Flask backend API with multi-layer authentication and role-based authorization, designed to work with Node.js frontends.

## Features

- **JWT Token Authentication**: Secure token-based authentication with access tokens
- **Role-Based Authorization**: Admin, Moderator, and User roles with different access levels
- **Token Revocation**: Secure logout with token blacklisting
- **CORS Support**: Configured for Node.js frontend integration
- **Password Security**: Bcrypt password hashing
- **Database**: SQLAlchemy with SQLite (easily configurable for PostgreSQL/MySQL)
- **API Documentation**: RESTful endpoints with proper error handling

## Project Structure

```
├── app.py              # Main Flask application
├── config.py           # Configuration management
├── models.py           # Database models (User, RevokedToken)
├── auth.py             # Authentication decorators
├── routes.py           # API routes and endpoints
├── .env                # Environment variables
├── pyproject.toml      # Dependencies and project config
└── README.md           # This file
```

## Installation

1. Install dependencies:
```bash
poetry install
```

2. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

3. Run the application:
```bash
python app.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Public Endpoints
- `GET /api/public/health` - Health check
- `GET /api/public/info` - API information

### Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout (requires token)

### User Endpoints (Authenticated)
- `GET /api/users/profile` - Get user profile
- `PUT /api/users/profile` - Update user profile
- `GET /api/users/moderator-data` - Moderator-only data

### Admin Endpoints (Admin only)
- `GET /api/admin/users` - List all users
- `PUT /api/admin/users/<id>` - Update user
- `DELETE /api/admin/users/<id>` - Delete user

## Usage Examples

### Register a new user
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

### Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "password": "securepassword123"
  }'
```

### Access protected endpoint
```bash
curl -X GET http://localhost:5000/api/users/profile \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

## Default Admin User

A default admin user is created automatically:
- **Username**: `admin`
- **Password**: `admin123`
- **Email**: `admin@example.com`

⚠️ **Important**: Change the default admin password in production!

## Roles & Permissions

### User
- View and update own profile
- Access basic user endpoints

### Moderator
- All User permissions
- Access moderator-specific data
- View user statistics

### Admin
- All Moderator permissions
- Manage all users (CRUD operations)
- View all user data
- Change user roles and status

## Security Features

- **JWT Tokens**: Secure authentication with configurable expiration
- **Password Hashing**: Bcrypt for secure password storage
- **Token Revocation**: Secure logout with token blacklisting
- **Role-Based Access Control**: Granular permissions by user role
- **CORS Configuration**: Secure cross-origin requests for Node.js frontend
- **Input Validation**: Request validation and sanitization
- **Error Handling**: Proper HTTP status codes and error messages

## Environment Configuration

Key environment variables in `.env`:

```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-key-here
DATABASE_URL=sqlite:///app.db
JWT_ACCESS_TOKEN_EXPIRES=3600
```

## Node.js Frontend Integration

This backend is configured to work with Node.js frontends running on:
- `http://localhost:3000`
- `http://localhost:3001`
- `http://127.0.0.1:3000`
- `http://127.0.0.1:3001`

To integrate with your Node.js frontend:

1. Include the JWT token in Authorization headers: `Authorization: Bearer <token>`
2. Handle 401 responses for expired/invalid tokens
3. Implement token refresh logic if needed
4. Store tokens securely (httpOnly cookies recommended for production)

## Database Migration

For production deployments with PostgreSQL/MySQL:

1. Update `DATABASE_URL` in `.env`
2. Run migrations:
```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
```

## Development

Run in development mode:
```bash
export FLASK_ENV=development
python app.py
```

## Production Deployment

1. Set environment variables for production
2. Use a production database (PostgreSQL recommended)
3. Configure proper secret keys
4. Set up reverse proxy (nginx)
5. Use WSGI server (gunicorn/uwsgi)
