import csv
import io
from datetime import datetime, timedelta
from flask import make_response
from models import Lead, Deal, LeadSource
from sqlalchemy import func
import json

def generate_leads_csv(user_id):
    """Generate CSV report of leads for a user"""
    leads = Lead.query.filter_by(user_id=user_id).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'Nome', 'Email', 'Telefone', 'Origem', 'Status', 'UTM Params', 'Data Criação'])
    
    # Write data
    for lead in leads:
        utm_str = json.dumps(lead.utm_params) if lead.utm_params else ''
        writer.writerow([
            lead.id,
            lead.name,
            lead.email or '',
            lead.phone or '',
            lead.source.source_name if lead.source else '',
            lead.status,
            utm_str,
            lead.created_at.strftime('%Y-%m-%d %H:%M:%S')
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=leads_{datetime.now().strftime("%Y%m%d")}.csv'
    
    return response

def generate_deals_csv(user_id):
    """Generate CSV report of deals for a user"""
    deals = Deal.query.join(Lead).filter(Lead.user_id == user_id).all()
    
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['ID', 'Lead', 'Email Lead', 'Etapa Atual', 'Valor Estimado', 'Valor Real', 'Data Criação', 'Data Fechamento'])
    
    # Write data
    for deal in deals:
        writer.writerow([
            deal.id,
            deal.lead.name if deal.lead else '',
            deal.lead.email if deal.lead else '', 
            deal.current_stage or '',
            float(deal.estimated_value) if deal.estimated_value else 0,
            float(deal.actual_value) if deal.actual_value else 0,
            deal.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            deal.closed_at.strftime('%Y-%m-%d %H:%M:%S') if deal.closed_at else ''
        ])
    
    output.seek(0)
    response = make_response(output.getvalue())
    response.headers['Content-Type'] = 'text/csv'
    response.headers['Content-Disposition'] = f'attachment; filename=deals_{datetime.now().strftime("%Y%m%d")}.csv'
    
    return response

def get_dashboard_stats(user_id):
    """Get dashboard statistics for a user"""
    from app import db
    
    # Total leads
    total_leads = Lead.query.filter_by(user_id=user_id).count()
    
    # New leads this month
    start_of_month = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    new_leads_month = Lead.query.filter(
        Lead.user_id == user_id,
        Lead.created_at >= start_of_month
    ).count()
    
    # Total deals
    total_deals = Deal.query.join(Lead).filter(Lead.user_id == user_id).count()
    
    # Deals won this month
    deals_won_month = Deal.query.join(Lead).filter(
        Lead.user_id == user_id,
        Deal.current_stage.ilike('%ganho%'),
        Deal.closed_at >= start_of_month
    ).count()
    
    # Total revenue (actual values from won deals)
    total_revenue = db.session.query(func.sum(Deal.actual_value)).join(Lead).filter(
        Lead.user_id == user_id,
        Deal.current_stage.ilike('%ganho%')
    ).scalar() or 0
    
    # Revenue this month
    revenue_month = db.session.query(func.sum(Deal.actual_value)).join(Lead).filter(
        Lead.user_id == user_id,
        Deal.current_stage.ilike('%ganho%'),
        Deal.closed_at >= start_of_month
    ).scalar() or 0
    
    # Open deals value
    open_deals_value = db.session.query(func.sum(Deal.estimated_value)).join(Lead).filter(
        Lead.user_id == user_id,
        ~Deal.current_stage.ilike('%ganho%'),
        ~Deal.current_stage.ilike('%perdido%')
    ).scalar() or 0
    
    return {
        'total_leads': total_leads,
        'new_leads_month': new_leads_month,
        'total_deals': total_deals,
        'deals_won_month': deals_won_month,
        'total_revenue': float(total_revenue),
        'revenue_month': float(revenue_month),
        'open_deals_value': float(open_deals_value)
    }

def get_leads_by_source(user_id):
    """Get leads count by source for analytics"""
    from app import db
    
    results = db.session.query(
        LeadSource.source_name,
        func.count(Lead.id).label('count')
    ).outerjoin(Lead).filter(
        Lead.user_id == user_id
    ).group_by(LeadSource.source_name).all()
    
    # Convert to dictionary format for easy template access
    source_dict = {}
    for r in results:
        source_dict[r.source_name] = r.count
    
    return source_dict

def get_deals_by_stage(user_id):
    """Get deals count by stage for analytics"""
    from app import db
    
    results = db.session.query(
        Deal.current_stage,
        func.count(Deal.id).label('count'),
        func.sum(Deal.estimated_value).label('total_value')
    ).join(Lead).filter(
        Lead.user_id == user_id,
        Deal.current_stage.isnot(None)
    ).group_by(Deal.current_stage).all()
    
    return [{
        'stage': r.current_stage,
        'count': r.count,
        'total_value': float(r.total_value or 0)
    } for r in results]
