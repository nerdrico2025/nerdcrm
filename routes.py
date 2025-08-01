from flask import render_template, request, redirect, url_for, flash, jsonify, session
from app import app, db
from models import User, Lead, Deal, Pipeline, LeadSource, Webhook
from auth import login_required, login_user, logout_user, get_current_user, api_key_required
from utils import generate_leads_csv, generate_deals_csv, get_dashboard_stats, get_leads_by_source, get_deals_by_stage
import json
import logging
from datetime import datetime

@app.route('/')
def index():
    """Main page - redirect to dashboard if logged in, otherwise show login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Email e senha são obrigatórios.', 'error')
            return render_template('login_modern.html')
        
        user = User.query.filter_by(email=email).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash(f'Bem-vindo, {user.name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Email ou senha incorretos.', 'error')
    
    return render_template('login_modern.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        company = request.form.get('company')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not all([name, email, password, confirm_password]):
            flash('Todos os campos obrigatórios devem ser preenchidos.', 'error')
            return render_template('register_modern.html')
        
        if password != confirm_password:
            flash('As senhas não coincidem.', 'error')
            return render_template('register_modern.html')
        
        if len(password) < 6:
            flash('A senha deve ter pelo menos 6 caracteres.', 'error')
            return render_template('register_modern.html')
        
        # Check if user already exists
        if User.query.filter_by(email=email).first():
            flash('Este email já está cadastrado.', 'error')
            return render_template('register_modern.html')
        
        # Create new user
        user = User(name=name, email=email, company=company)
        user.set_password(password)
        
        try:
            db.session.add(user)
            db.session.commit()
            
            # Create default pipeline for new user
            user.get_default_pipeline()
            
            flash('Cadastro realizado com sucesso! Faça login para continuar.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            db.session.rollback()
            logging.error(f"Error creating user: {e}")
            flash('Erro ao criar conta. Tente novamente.', 'error')
    
    return render_template('register_modern.html')

@app.route('/logout')
def logout():
    """User logout"""
    logout_user()
    flash('Você foi desconectado com sucesso.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard with statistics"""
    user = get_current_user()
    stats = get_dashboard_stats(user.id)
    
    # Get lead sources data
    lead_sources = get_leads_by_source(user.id)
    
    # Recent leads (last 10)
    recent_leads = Lead.query.filter_by(user_id=user.id).order_by(Lead.created_at.desc()).limit(10).all()
    
    # Recent deals (last 10)
    recent_deals = Deal.query.join(Lead).filter(Lead.user_id == user.id).order_by(Deal.created_at.desc()).limit(10).all()
    
    return render_template('dashboard_modern.html', 
                         user=user, 
                         stats=stats, 
                         lead_sources=lead_sources,
                         recent_leads=recent_leads,
                         recent_deals=recent_deals)

@app.route('/leads')
@login_required
def leads():
    """Leads management page"""
    user = get_current_user()
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Filter by source if specified
    source_filter = request.args.get('source')
    query = Lead.query.filter_by(user_id=user.id)
    
    if source_filter:
        query = query.filter(Lead.source.has(source_name=source_filter))
    
    leads_pagination = query.order_by(Lead.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get all sources for filter dropdown
    sources = LeadSource.query.all()
    
    return render_template('leads.html', 
                         leads=leads_pagination.items,
                         pagination=leads_pagination,
                         sources=sources,
                         current_source=source_filter)

@app.route('/leads/add', methods=['POST'])
@login_required
def add_lead():
    """Add new lead"""
    user = get_current_user()
    
    name = request.form.get('name')
    email = request.form.get('email')
    phone = request.form.get('phone')
    source_name = request.form.get('source')
    
    if not name:
        flash('Nome é obrigatório.', 'error')
        return redirect(url_for('leads'))
    
    # Get or create source
    source = None
    if source_name:
        source = LeadSource.query.filter_by(source_name=source_name).first()
    
    lead = Lead(
        user_id=user.id,
        name=name,
        email=email,
        phone=phone,
        source_id=source.id if source else None
    )
    
    try:
        db.session.add(lead)
        db.session.commit()
        flash('Lead adicionado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error adding lead: {e}")
        flash('Erro ao adicionar lead.', 'error')
    
    return redirect(url_for('leads'))

@app.route('/leads/<int:lead_id>/delete', methods=['POST'])
@login_required
def delete_lead(lead_id):
    """Delete lead"""
    user = get_current_user()
    lead = Lead.query.filter_by(id=lead_id, user_id=user.id).first()
    
    if not lead:
        flash('Lead não encontrado.', 'error')
        return redirect(url_for('leads'))
    
    try:
        db.session.delete(lead)
        db.session.commit()
        flash('Lead removido com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error deleting lead: {e}")
        flash('Erro ao remover lead.', 'error')
    
    return redirect(url_for('leads'))

@app.route('/deals')
@login_required  
def deals():
    """Deals management page"""
    user = get_current_user()
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Get user's pipeline
    pipeline = user.get_default_pipeline()
    stages = pipeline.get_stages()
    
    # Filter by stage if specified
    stage_filter = request.args.get('stage')
    query = Deal.query.join(Lead).filter(Lead.user_id == user.id)
    
    if stage_filter:
        query = query.filter(Deal.current_stage == stage_filter)
    
    deals_pagination = query.order_by(Deal.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Get leads without deals for creating new deals
    available_leads = Lead.query.filter_by(user_id=user.id).filter(
        ~Lead.deals.any()
    ).all()
    
    return render_template('deals.html',
                         deals=deals_pagination.items,
                         pagination=deals_pagination,
                         stages=stages,
                         current_stage=stage_filter,
                         available_leads=available_leads,
                         pipeline=pipeline)

@app.route('/deals/add', methods=['POST'])
@login_required
def add_deal():
    """Add new deal"""
    user = get_current_user()
    
    lead_id = request.form.get('lead_id', type=int)
    estimated_value = request.form.get('estimated_value', type=float)
    stage = request.form.get('stage')
    
    if not lead_id:
        flash('Lead é obrigatório.', 'error')
        return redirect(url_for('deals'))
    
    # Verify lead belongs to user
    lead = Lead.query.filter_by(id=lead_id, user_id=user.id).first()
    if not lead:
        flash('Lead não encontrado.', 'error')
        return redirect(url_for('deals'))
    
    # Get user's pipeline
    pipeline = user.get_default_pipeline()
    
    deal = Deal(
        lead_id=lead_id,
        pipeline_id=pipeline.id,
        current_stage=stage or pipeline.get_stages()[0],
        estimated_value=estimated_value or 0
    )
    
    try:
        db.session.add(deal)
        db.session.commit()
        flash('Deal criado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error adding deal: {e}")
        flash('Erro ao criar deal.', 'error')
    
    return redirect(url_for('deals'))

@app.route('/deals/<int:deal_id>/move', methods=['POST'])
@login_required
def move_deal(deal_id):
    """Move deal to different stage"""
    user = get_current_user()
    new_stage = request.form.get('stage')
    
    deal = Deal.query.join(Lead).filter(
        Deal.id == deal_id,
        Lead.user_id == user.id
    ).first()
    
    if not deal:
        flash('Deal não encontrado.', 'error')
        return redirect(url_for('deals'))
    
    deal.current_stage = new_stage
    
    # If moving to a closed stage, set closed_at and actual_value
    if 'ganho' in new_stage.lower() or 'perdido' in new_stage.lower():
        if not deal.closed_at:
            deal.closed_at = datetime.utcnow()
        
        # If won, set actual value to estimated if not already set
        if 'ganho' in new_stage.lower() and not deal.actual_value:
            deal.actual_value = deal.estimated_value
    
    try:
        db.session.commit()
        flash('Deal movido com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error moving deal: {e}")
        flash('Erro ao mover deal.', 'error')
    
    return redirect(url_for('deals'))

@app.route('/deals/<int:deal_id>/update-value', methods=['POST'])
@login_required
def update_deal_value(deal_id):
    """Update deal values"""
    user = get_current_user()
    
    deal = Deal.query.join(Lead).filter(
        Deal.id == deal_id,
        Lead.user_id == user.id
    ).first()
    
    if not deal:
        flash('Deal não encontrado.', 'error')
        return redirect(url_for('deals'))
    
    estimated_value = request.form.get('estimated_value', type=float)
    actual_value = request.form.get('actual_value', type=float)
    
    if estimated_value is not None:
        deal.estimated_value = estimated_value
    if actual_value is not None:
        deal.actual_value = actual_value
    
    try:
        db.session.commit()
        flash('Valores atualizados com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error updating deal values: {e}")
        flash('Erro ao atualizar valores.', 'error')
    
    return redirect(url_for('deals'))

@app.route('/pipelines')
@login_required
def pipelines():
    """Pipeline management page"""
    user = get_current_user()
    pipeline = user.get_default_pipeline()
    stages = pipeline.get_stages()
    
    return render_template('pipelines.html', pipeline=pipeline, stages=stages)

@app.route('/pipelines/update', methods=['POST'])
@login_required
def update_pipeline():
    """Update pipeline stages"""
    user = get_current_user()
    pipeline = user.get_default_pipeline()
    
    # Get stages from form (assuming they come as stage_0, stage_1, etc.)
    stages = []
    i = 0
    while f'stage_{i}' in request.form:
        stage_name = request.form.get(f'stage_{i}').strip()
        if stage_name:
            stages.append(stage_name)
        i += 1
    
    if not stages:
        flash('Pelo menos uma etapa é obrigatória.', 'error')
        return redirect(url_for('pipelines'))
    
    pipeline.set_stages(stages)
    
    try:
        db.session.commit()
        flash('Pipeline atualizado com sucesso!', 'success')
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error updating pipeline: {e}")
        flash('Erro ao atualizar pipeline.', 'error')
    
    return redirect(url_for('pipelines'))

@app.route('/analytics')
@login_required
def analytics():
    """Analytics page with charts"""
    user = get_current_user()
    
    # Get data for charts
    leads_by_source = get_leads_by_source(user.id)
    deals_by_stage = get_deals_by_stage(user.id)
    
    return render_template('analytics.html',
                         leads_by_source=leads_by_source,
                         deals_by_stage=deals_by_stage)

@app.route('/export/leads')
@login_required
def export_leads():
    """Export leads to CSV"""
    user = get_current_user()
    return generate_leads_csv(user.id)

@app.route('/export/deals')
@login_required
def export_deals():
    """Export deals to CSV"""
    user = get_current_user()
    return generate_deals_csv(user.id)

@app.route('/webhook', methods=['POST'])
@api_key_required
def webhook():
    """Webhook endpoint for receiving leads"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No JSON data provided'}), 400
        
        # Log webhook payload
        webhook_record = Webhook(payload=data)
        db.session.add(webhook_record)
        
        # Extract lead data
        name = data.get('name')
        email = data.get('email')
        phone = data.get('phone')
        source_name = data.get('source', 'webhook')
        utm_params = data.get('utm_params')
        user_id = data.get('user_id')  # This should be provided in the webhook
        
        if not name or not user_id:
            webhook_record.processed = False
            db.session.commit()
            return jsonify({'error': 'Name and user_id are required'}), 400
        
        # Verify user exists
        user = User.query.get(user_id)
        if not user:
            webhook_record.processed = False
            db.session.commit()
            return jsonify({'error': 'Invalid user_id'}), 400
        
        # Get or create source
        source = LeadSource.query.filter_by(source_name=source_name).first()
        if not source:
            source = LeadSource(source_name=source_name)
            db.session.add(source)
            db.session.flush()  # Get the ID
        
        # Create lead
        lead = Lead(
            user_id=user_id,
            name=name,
            email=email,
            phone=phone,
            source_id=source.id,
            utm_params=utm_params
        )
        
        db.session.add(lead)
        webhook_record.processed = True
        db.session.commit()
        
        logging.info(f"Lead created via webhook: {name} ({email})")
        
        return jsonify({
            'success': True,
            'lead_id': lead.id,
            'message': 'Lead created successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Webhook error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('500.html'), 500
