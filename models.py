from datetime import datetime
from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
import json

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    company = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    leads = db.relationship('Lead', backref='user', lazy=True, cascade='all, delete-orphan')
    pipelines = db.relationship('Pipeline', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def generate_token(self):
        """Generate JWT token for user"""
        return create_access_token(identity=self.id)
    
    def get_default_pipeline(self):
        """Get or create default pipeline for user"""
        pipeline = Pipeline.query.filter_by(user_id=self.id, name='Pipeline Padrão').first()
        if not pipeline:
            default_stages = ['Novo', 'Contato Inicial', 'Proposta', 'Negociação', 'Fechado - Ganho', 'Fechado - Perdido']
            pipeline = Pipeline(
                user_id=self.id,
                name='Pipeline Padrão',
                stages=json.dumps(default_stages)
            )
            db.session.add(pipeline)
            db.session.commit()
        return pipeline

class LeadSource(db.Model):
    __tablename__ = 'lead_sources'
    
    id = db.Column(db.Integer, primary_key=True)
    source_name = db.Column(db.String(50), unique=True, nullable=False)
    
    # Relationships
    leads = db.relationship('Lead', backref='source', lazy=True)

class Lead(db.Model):
    __tablename__ = 'leads'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255))
    phone = db.Column(db.String(20))
    source_id = db.Column(db.Integer, db.ForeignKey('lead_sources.id'))
    utm_params = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='new')
    
    # Relationships
    deals = db.relationship('Deal', backref='lead', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert lead to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'phone': self.phone,
            'source': self.source.source_name if self.source else None,
            'utm_params': self.utm_params,
            'created_at': self.created_at.isoformat(),
            'status': self.status
        }

class Pipeline(db.Model):
    __tablename__ = 'pipelines'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    stages = db.Column(db.JSON, nullable=False)  # JSON array of stage names
    
    # Relationships
    deals = db.relationship('Deal', backref='pipeline', lazy=True)
    
    def get_stages(self):
        """Get stages as Python list"""
        if isinstance(self.stages, str):
            return json.loads(self.stages)
        return self.stages or []
    
    def set_stages(self, stages_list):
        """Set stages from Python list"""
        self.stages = json.dumps(stages_list)

class Deal(db.Model):
    __tablename__ = 'deals'
    
    id = db.Column(db.Integer, primary_key=True)
    lead_id = db.Column(db.Integer, db.ForeignKey('leads.id'), nullable=False)
    pipeline_id = db.Column(db.Integer, db.ForeignKey('pipelines.id'))
    current_stage = db.Column(db.String(50))
    estimated_value = db.Column(db.Numeric(10, 2))
    actual_value = db.Column(db.Numeric(10, 2))
    closed_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def is_closed_won(self):
        """Check if deal is closed and won"""
        return self.current_stage and 'ganho' in self.current_stage.lower()
    
    def is_closed_lost(self):
        """Check if deal is closed and lost"""
        return self.current_stage and 'perdido' in self.current_stage.lower()
    
    def is_open(self):
        """Check if deal is still open"""
        return not (self.is_closed_won() or self.is_closed_lost())
    
    def to_dict(self):
        """Convert deal to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'lead_name': self.lead.name if self.lead else None,
            'lead_email': self.lead.email if self.lead else None,
            'current_stage': self.current_stage,
            'estimated_value': float(self.estimated_value) if self.estimated_value else 0,
            'actual_value': float(self.actual_value) if self.actual_value else 0,
            'created_at': self.created_at.isoformat(),
            'closed_at': self.closed_at.isoformat() if self.closed_at else None
        }

class Webhook(db.Model):
    __tablename__ = 'webhooks'
    
    id = db.Column(db.Integer, primary_key=True)
    payload = db.Column(db.JSON, nullable=False)
    received_at = db.Column(db.DateTime, default=datetime.utcnow)
    processed = db.Column(db.Boolean, default=False)
