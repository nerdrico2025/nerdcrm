# NerdCRM

## Overview

NerdCRM is a comprehensive customer relationship management system built with Flask, designed for small to medium businesses. The application provides lead tracking, deal management, pipeline customization, and analytics capabilities. It features a modern web interface with both dark and light theme support and includes webhook functionality for automated lead capture from external sources.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Backend Architecture
- **Framework**: Flask with SQLAlchemy ORM for database operations
- **Authentication**: Dual authentication system using both session-based authentication for web users and JWT tokens for API access
- **Database**: PostgreSQL with SQLAlchemy models for users, leads, deals, pipelines, lead sources, and webhooks
- **Security**: Password hashing with Werkzeug, API key validation for webhooks, and proxy-aware middleware (ProxyFix)

### Frontend Architecture
- **Templates**: Jinja2 templating with Bootstrap 5 for responsive UI
- **Styling**: Dark theme implementation using Bootstrap Agent Dark Theme
- **JavaScript**: Chart.js for analytics visualization and custom JavaScript for dashboard animations
- **Icons**: Font Awesome for consistent iconography

### Data Models
- **User Management**: User accounts with company association and cascade deletion for related records
- **Lead Tracking**: Lead sources, UTM parameter storage, and status management
- **Sales Pipeline**: Customizable pipeline stages stored as JSON, deal progression tracking
- **Analytics**: Automated calculation of conversion rates, monthly statistics, and revenue metrics

### API Design
- **Webhook Endpoints**: Secure API endpoints with key-based authentication for external lead capture
- **Export Functionality**: CSV export capabilities for leads and deals data
- **RESTful Patterns**: Standard HTTP methods for CRUD operations on all entities

### Database Schema
- **Users**: Core user management with encrypted passwords
- **Lead Sources**: Predefined tracking sources (paid_google, paid_meta, organic, social_media, referral, other)
- **Leads**: Contact information with UTM tracking and source attribution
- **Deals**: Sales opportunities linked to leads with value tracking
- **Pipelines**: User-customizable sales stages with JSON storage
- **Webhooks**: External integration logging and validation

### Security Implementation
- **Authentication Decorators**: Separate decorators for web login (`@login_required`) and API access (`@api_key_required`)
- **Password Security**: Werkzeug password hashing with salt
- **Session Management**: Flask session handling with secure logout procedures
- **Input Validation**: Form validation and SQL injection prevention through SQLAlchemy

## External Dependencies

### Core Dependencies
- **Flask**: Web framework with SQLAlchemy for ORM and JWT Extended for token management
- **PostgreSQL**: Primary database for all application data
- **Bootstrap 5**: Frontend framework with Agent Dark Theme for consistent styling
- **Chart.js**: JavaScript charting library for analytics visualization

### Development Tools
- **Font Awesome**: Icon library for UI consistency
- **Werkzeug**: WSGI utilities and security helpers
- **Python Logging**: Built-in logging for application monitoring

### Deployment Considerations
- **Environment Variables**: Configuration through DATABASE_URL and SESSION_SECRET
- **WSGI**: ProxyFix middleware for proper header handling in production
- **Database Pooling**: Connection pool management with pre-ping and recycle settings