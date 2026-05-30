from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import os
import sqlite3
from datetime import datetime, timedelta
import json
import random

app = Flask(__name__)
app.secret_key = 'ration-card-secret-key-2024'

# Create necessary directories
os.makedirs('templates', exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)
os.makedirs('templates/admin', exist_ok=True)

# Family data for each user
USER_FAMILIES = {
    'RC2024001': {  # Saravanan
        'card_holder': {'name': 'Saravanan', 'age': 48, 'relation': 'Self'},
        'members': [
            {'name': 'Uma', 'age': 43, 'relation': 'Wife', 'aadhaar': '123456789012'},
            {'name': 'Sadhana', 'age': 18, 'relation': 'Daughter', 'aadhaar': '234567890123'},
            {'name': 'Shwetha', 'age': 23, 'relation': 'Daughter', 'aadhaar': '345678901234'}
        ]
    },
    'RC2024002': {  # Cibi
        'card_holder': {'name': 'Cibi', 'age': 42, 'relation': 'Self'},
        'members': [
            {'name': 'Revathi', 'age': 42, 'relation': 'Wife', 'aadhaar': '456789012345'},
            {'name': 'Srinithi', 'age': 19, 'relation': 'Son', 'aadhaar': '567890123456'},
        ]
    },
    'RC2024003': {  # Easwaramurthy
        'card_holder': {'name': 'Easwaramurthy', 'age': 65, 'relation': 'Self'},
        'members': [
            {'name': 'Ganga Gowri', 'age': 43, 'relation': 'Wife', 'aadhaar': '789012345678'},
            {'name': 'Dhanavarshini', 'age': 24, 'relation': 'Daughter', 'aadhaar': '890123456789'},
            {'name': 'Vedhavarshini', 'age': 20, 'relation': 'Daughter', 'aadhaar': '901234567890'},
            {'name': 'Amirthavarshini', 'age': 19, 'relation': 'Daughter', 'aadhaar': '012345678901'}
        ]
    },
    'RC2024004': {  # Murugan
        'card_holder': {'name': 'Murugan', 'age': 52, 'relation': 'Self'},
        'members': [
            {'name': 'Kanchana', 'age': 42, 'relation': 'Wife', 'aadhaar': '112233445566'},
            {'name': 'Kavitha', 'age': 22, 'relation': 'Daughter', 'aadhaar': '223344556677'},
            {'name': 'Keerthana', 'age': 19, 'relation': 'Daughter', 'aadhaar': '334455667788'},
        ]
    },
    'ADMIN001': {  # Admin
        'card_holder': {'name': 'San', 'age': 35, 'relation': 'Self'},
        'members': [
            {'name': 'Sara', 'age': 32, 'relation': 'Wife', 'aadhaar': '556677889900'},
            {'name': 'Achu', 'age': 10, 'relation': 'Son', 'aadhaar': '667788990011'}
        ]
    }
}

# Quota based on card type
CARD_QUOTAS = {
    'AAY': {'rice': 35, 'wheat': 10, 'sugar': 3, 'kerosene': 5, 'color': 'danger', 'label': 'Antyodaya Anna Yojana'},
    'PHH': {'rice': 25, 'wheat': 8, 'sugar': 2, 'kerosene': 4, 'color': 'warning', 'label': 'Priority Household'},
    'APL': {'rice': 15, 'wheat': 6, 'sugar': 1.5, 'kerosene': 3, 'color': 'info', 'label': 'Above Poverty Line'},
    'BPL': {'rice': 20, 'wheat': 7, 'sugar': 2, 'kerosene': 4, 'color': 'secondary', 'label': 'Below Poverty Line'}
}

# Notification System
NOTIFICATIONS = {
    'RC2024001': [  # Saravanan
        {
            'id': 1,
            'title': '🎉 Festival Offer!',
            'message': 'Extra 2kg sugar for Diwali festival available this month',
            'type': 'offer',
            'date': '2024-11-10',
            'read': False,
            'important': True
        },
        {
            'id': 2,
            'title': '📅 Last Date Reminder',
            'message': 'Collect your monthly quota before 25th November',
            'type': 'reminder',
            'date': '2024-11-20',
            'read': False,
            'important': True
        },
        {
            'id': 3,
            'title': '🛒 Stock Available',
            'message': 'Fresh stock of rice and wheat available at your ration shop',
            'type': 'stock',
            'date': '2024-11-05',
            'read': True,
            'important': False
        }
    ],
    'RC2024002': [  # Cibi
        {
            'id': 1,
            'title': '🎁 Special Offer',
            'message': 'Get extra 1kg dal for this month',
            'type': 'offer',
            'date': '2024-11-12',
            'read': False,
            'important': False
        },
        {
            'id': 2,
            'title': '⏰ Last Date',
            'message': 'Collect quota before month end',
            'type': 'reminder',
            'date': '2024-11-25',
            'read': False,
            'important': True
        }
    ],
    'RC2024003': [  # Easwaramurthy
        {
            'id': 1,
            'title': '📢 Important Notice',
            'message': 'Your card verification is pending. Please visit ration office.',
            'type': 'alert',
            'date': '2024-11-08',
            'read': False,
            'important': True
        }
    ],
    'RC2024004': [  # Murugan
        {
            'id': 1,
            'title': '💰 New Scheme',
            'message': 'Extra subsidy available for BPL card holders',
            'type': 'scheme',
            'date': '2024-11-01',
            'read': False,
            'important': True
        }
    ],
    'ADMIN001': [  # Admin
        {
            'id': 1,
            'title': '📊 System Alert',
            'message': 'Low stock warning: Sugar running low in Shop No. 5',
            'type': 'alert',
            'date': '2024-11-15',
            'read': False,
            'important': True
        }
    ]
}

# ==================== HELPER FUNCTIONS ====================

def get_item_price(item_name):
    """Get price for an item"""
    prices = {
        'Rice': 3,
        'Wheat': 2,
        'Sugar': 13.5,
        'Kerosene': 25,
        'Dal': 30,
        'Oil': 45
    }
    return prices.get(item_name, 0)

# ==================== USER ROUTES (IN CORRECT ORDER) ====================

@app.route('/')
def home():
    """Home page"""
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        card_number = request.form.get('card_number')
        
        # Demo users
        demo_users = {
            'RC2024001': {'name': 'Saravanan', 'card_type': 'AAY', 'is_admin': False},
            'RC2024002': {'name': 'Cibi', 'card_type': 'PHH', 'is_admin': False},
            'RC2024003': {'name': 'Easwaramurthy', 'card_type': 'APL', 'is_admin': False},
            'RC2024004': {'name': 'Murugan', 'card_type': 'BPL', 'is_admin': False},
            'ADMIN001': {'name': 'San', 'card_type': 'AAY', 'is_admin': True}
        }
        
        if card_number in demo_users:
            user = demo_users[card_number]
            session['user_id'] = card_number
            session['card_number'] = card_number
            session['name'] = user['name']
            session['card_type'] = user['card_type']
            session['is_admin'] = user['is_admin']
            
            flash(f'Welcome {user["name"]}!', 'success')
            
            if user['is_admin']:
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid ration card number. Try: RC2024001, RC2024002, RC2024003, RC2024004 or ADMIN001', 'danger')
    
    return render_template('login.html')

# ======== QUICK ACTION ROUTES (MUST BE BEFORE DASHBOARD) ========

@app.route('/purchase', methods=['GET', 'POST'])
def purchase():
    """Purchase items page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    card_number = session['card_number']
    
    if request.method == 'POST':
        # Get purchase data
        item_name = request.form.get('item_name')
        quantity = float(request.form.get('quantity', 0))
        
        # Record purchase
        purchase_record = {
            'user_id': card_number,
            'user_name': session['name'],
            'item_name': item_name,
            'quantity': quantity,
            'price': get_item_price(item_name),
            'date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'transaction_id': f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(100, 999)}"
        }
        
        # Add to purchase history
        if 'purchase_history' not in session:
            session['purchase_history'] = []
        
        session['purchase_history'].append(purchase_record)
        
        flash(f'Purchase successful! {quantity}kg of {item_name} purchased.', 'success')
        return redirect(url_for('history'))
    
    # Get available items
    items = [
        {'name': 'Rice', 'price': 3, 'unit': 'kg', 'available': True},
        {'name': 'Wheat', 'price': 2, 'unit': 'kg', 'available': True},
        {'name': 'Sugar', 'price': 13.5, 'unit': 'kg', 'available': True},
        {'name': 'Kerosene', 'price': 25, 'unit': 'liters', 'available': True},
        {'name': 'Dal', 'price': 30, 'unit': 'kg', 'available': True},
        {'name': 'Oil', 'price': 45, 'unit': 'liters', 'available': True}
    ]
    
    return render_template('purchase.html', 
                         items=items, 
                         CARD_QUOTAS=CARD_QUOTAS, 
                         session=session)

@app.route('/history')
def history():
    """Purchase history page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Get purchase history from session
    purchase_history = session.get('purchase_history', [])
    
    # Sample data if no purchases yet
    if not purchase_history:
        purchase_history = [
            {
                'item_name': 'Rice',
                'quantity': 5,
                'price': 3,
                'date': '2024-11-10 10:30:00',
                'transaction_id': 'TXN202411101030001'
            },
            {
                'item_name': 'Wheat',
                'quantity': 3,
                'price': 2,
                'date': '2024-11-05 14:20:00',
                'transaction_id': 'TXN202411051420002'
            }
        ]
    
    return render_template('history.html', purchases=purchase_history)

@app.route('/complaint', methods=['GET', 'POST'])
def complaint():
    """File complaint page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Sample ration shops
    ration_shops = [
        {'id': 1, 'shop_name': 'Fair Price Shop No. 1'},
        {'id': 2, 'shop_name': 'Fair Price Shop No. 2'},
        {'id': 3, 'shop_name': 'Fair Price Shop No. 3'}
    ]
    
    if request.method == 'POST':
        # Get complaint data
        complaint_type = request.form.get('complaint_type')
        shop_id = int(request.form.get('shop_id', 1))
        description = request.form.get('description')
        priority = request.form.get('priority', 'Medium')
        
        # Get shop name
        shop = next((s for s in ration_shops if s['id'] == shop_id), None)
        shop_name = shop['shop_name'] if shop else 'Unknown Shop'
        
        # Create complaint object
        new_complaint = {
            'id': random.randint(1000, 9999),
            'card_number': session['card_number'],
            'name': session['name'],
            'shop_id': shop_id,
            'shop_name': shop_name,
            'type': complaint_type,
            'description': description,
            'status': 'Pending',
            'date': datetime.now().strftime('%Y-%m-%d'),
            'priority': priority
        }
        
        # Add to session
        if 'user_complaints' not in session:
            session['user_complaints'] = []
        
        session['user_complaints'].append(new_complaint)
        
        flash('Complaint submitted successfully! We will review it soon.', 'success')
        return redirect(url_for('complaint_status'))
    
    return render_template('complaint.html', ration_shops=ration_shops)

@app.route('/complaint/status')
def complaint_status():
    """View complaint status"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    # Get user's complaints from session
    user_complaints = session.get('user_complaints', [])
    
    return render_template('complaint_status.html', complaints=user_complaints)

@app.route('/print/card')
def print_card():
    """Print ration card details"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    card_number = session['card_number']
    
    # Get user's family data
    family_data = USER_FAMILIES.get(card_number, {
        'card_holder': {'name': session['name'], 'age': 40, 'relation': 'Self'},
        'members': []
    })
    
    # Get quota based on card type
    quota_data = CARD_QUOTAS.get(session['card_type'], CARD_QUOTAS['APL'])
    
    print_data = {
        'user': {
            'name': session.get('name'),
            'card_number': session.get('card_number'),
            'card_type': session.get('card_type'),
            'card_label': quota_data['label'],
            'card_color': quota_data['color'],
            'issue_date': '2023-01-15',
            'expiry_date': '2028-01-15',
            'address': '123 Main Street, Chennai, Tamil Nadu - 600001',
            'phone': '+91 9876543210',
            'ration_shop': 'Fair Price Shop No. 15',
            'shop_address': 'Anna Nagar, Chennai'
        },
        'family': family_data['members'],
        'card_holder': family_data['card_holder'],
        'quota': quota_data,
        'print_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'print_id': f"PRINT{datetime.now().strftime('%Y%m%d%H%M%S')}"
    }
    
    return render_template('print_card.html', **print_data)

# ======== MAIN DASHBOARD (MUST BE AFTER ALL QUICK ACTION ROUTES) ========

@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    card_number = session['card_number']
    
    # Get user's family data
    family_data = USER_FAMILIES.get(card_number, {
        'card_holder': {'name': session['name'], 'age': 40, 'relation': 'Self'},
        'members': []
    })
    
    # Get quota based on card type
    quota_data = CARD_QUOTAS.get(session['card_type'], CARD_QUOTAS['APL'])
    
    # Get notifications for this user
    user_notifications = NOTIFICATIONS.get(card_number, [])
    
    # Count unread notifications
    unread_count = sum(1 for n in user_notifications if not n.get('read', False))
    
    # Get recent notifications (max 3)
    recent_notifications = sorted(
        user_notifications,
        key=lambda x: x['date'],
        reverse=True
    )[:3]
    
    demo_data = {
        'user': {
            'name': session.get('name'),
            'card_number': session.get('card_number'),
            'card_type': session.get('card_type'),
            'card_label': quota_data['label'],
            'card_color': quota_data['color']
        },
        'family': family_data['members'],
        'card_holder': family_data['card_holder'],
        'availability': [
            {'item_name': 'Rice', 'price': 3, 'available_quantity': 800, 'id': 1, 'unit': 'kg'},
            {'item_name': 'Wheat', 'price': 2, 'available_quantity': 600, 'id': 2, 'unit': 'kg'},
            {'item_name': 'Sugar', 'price': 13.5, 'available_quantity': 450, 'id': 3, 'unit': 'kg'},
            {'item_name': 'Kerosene', 'price': 25, 'available_quantity': 250, 'id': 4, 'unit': 'liters'},
            {'item_name': 'Dal', 'price': 30, 'available_quantity': 200, 'id': 5, 'unit': 'kg'},
            {'item_name': 'Oil', 'price': 45, 'available_quantity': 150, 'id': 6, 'unit': 'liters'}
        ],
        'quota': {
            'rice_quota': quota_data['rice'],
            'wheat_quota': quota_data['wheat'],
            'sugar_quota': quota_data['sugar'],
            'kerosene_quota': quota_data['kerosene'],
            'dal_quota': 2,
            'oil_quota': 1
        },
        'total_family_members': len(family_data['members']) + 1,
        'unread_count': unread_count,
        'recent_notifications': recent_notifications
    }
    
    return render_template('dashboard.html', **demo_data)

# ======== OTHER USER ROUTES ========

@app.route('/profile')
def profile():
    """User profile page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    card_number = session['card_number']
    
    # Get user's family data
    family_data = USER_FAMILIES.get(card_number, {
        'card_holder': {'name': session['name'], 'age': 40, 'relation': 'Self'},
        'members': []
    })
    
    # Get quota based on card type
    quota_data = CARD_QUOTAS.get(session['card_type'], CARD_QUOTAS['APL'])
    
    profile_data = {
        'user': {
            'name': session.get('name'),
            'card_number': session.get('card_number'),
            'card_type': session.get('card_type'),
            'card_label': quota_data['label'],
            'card_color': quota_data['color'],
            'issue_date': '2023-01-15',
            'expiry_date': '2028-01-15',
            'address': '123 Main Street, Chennai, Tamil Nadu - 600001',
            'phone': '+91 9876543210',
            'ration_shop': 'Fair Price Shop No. 15',
            'shop_address': 'Anna Nagar, Chennai'
        },
        'family': family_data['members'],
        'card_holder': family_data['card_holder'],
        'total_members': len(family_data['members']) + 1
    }
    
    return render_template('profile.html', **profile_data)

@app.route('/family')
def family():
    """Family details page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    card_number = session['card_number']
    
    # Get user's family data
    family_data = USER_FAMILIES.get(card_number, {
        'card_holder': {'name': session['name'], 'age': 40, 'relation': 'Self'},
        'members': []
    })
    
    return render_template('family.html', 
                         family_data=family_data,
                         total_members=len(family_data['members']) + 1)

# ======== NOTIFICATION ROUTES ========

@app.route('/notifications')
def notifications():
    """Notifications page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    card_number = session['card_number']
    user_notifications = NOTIFICATIONS.get(card_number, [])
    
    # Count unread notifications
    unread_count = sum(1 for n in user_notifications if not n.get('read', False))
    
    return render_template('notifications.html',
                         notifications=user_notifications,
                         unread_count=unread_count)

@app.route('/notifications/count')
def notifications_count():
    """Get unread notifications count (for navbar badge)"""
    if 'user_id' not in session:
        return jsonify({'count': 0})
    
    card_number = session['card_number']
    user_notifications = NOTIFICATIONS.get(card_number, [])
    
    # Count unread notifications
    unread_count = sum(1 for n in user_notifications if not n.get('read', False))
    
    return jsonify({'count': unread_count})

@app.route('/notifications/mark_read/<int:notification_id>', methods=['POST'])
def mark_notification_read(notification_id):
    """Mark a notification as read"""
    if 'user_id' not in session:
        return jsonify({'success': False})
    
    card_number = session['card_number']
    
    # Find and mark notification as read
    if card_number in NOTIFICATIONS:
        for notification in NOTIFICATIONS[card_number]:
            if notification['id'] == notification_id:
                notification['read'] = True
                break
    
    return jsonify({'success': True})

# ======== ADMIN ROUTES ========

@app.route('/admin/dashboard')
def admin_dashboard():
    """Admin dashboard"""
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Admin access required', 'danger')
        return redirect(url_for('login'))
    
    return render_template('admin/admin_dashboard.html')

# ======== LOGOUT ========

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    flash('You have been logged out successfully', 'info')
    return redirect(url_for('home'))

# ======== API ENDPOINTS ========

@app.route('/api/family/<card_number>')
def api_family(card_number):
    """API to get family details"""
    if card_number in USER_FAMILIES:
        return {
            'success': True,
            'data': USER_FAMILIES[card_number],
            'total_members': len(USER_FAMILIES[card_number]['members']) + 1
        }
    return {'success': False, 'message': 'Card not found'}

@app.route('/api/quotas')
def api_quotas():
    """API to get all quotas"""
    return {'success': True, 'data': CARD_QUOTAS}

@app.route('/api/status')
def api_status():
    return {'status': 'running', 'message': 'Ration Card System API is working'}

# ======== MAIN ========

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 Ration Card System Starting...")
    print("=" * 50)
    print("\nAccess the application at:")
    print("👉 http://localhost:5000")
    print("\nDemo Login Credentials:")
    print("📱 RC2024001 - Saravanan (AAY Card Holder)")
    print("📱 RC2024002 - Cibi (PHH Card Holder)")
    print("📱 RC2024003 - Easwaramurthy (APL Card Holder)")
    print("📱 RC2024004 - Murugan (BPL Card Holder)")
    print("👑 ADMIN001 - Admin User (Full System Access)")
    print("\n" + "=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)