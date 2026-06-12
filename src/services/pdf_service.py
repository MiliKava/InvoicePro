import json
import os
from datetime import datetime

from jinja2 import Environment, FileSystemLoader
from weasyprint import HTML

from src.helpers import amount_to_words, sanitize_filename


def load_settings(template_dir='templates'):
    settings_path = os.path.join(template_dir, 'invoice_settings.json')
    if os.path.exists(settings_path):
        try:
            with open(settings_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            pass
    return {}

def generate_invoice_pdf(record, template_dir='templates'):
    env = Environment(loader=FileSystemLoader(template_dir))
    template = env.get_template('invoice_template.html')

    if 'items' in record and record['items']:
        subtotal = sum(item['quantity'] * item['price'] for item in record['items'])
        items_list = record['items']
    else:
        subtotal = record.get('quantity', 0) * record.get('price', 0)
        items_list = [{
            'product_name': record.get('product_name', ''),
            'quantity': record.get('quantity', 0),
            'price': record.get('price', 0)
        }]

    settings = load_settings(template_dir)
    company_gstin = settings.get("company_gstin", "").strip()
    customer_gstin = record.get("customer_gstin", "").strip()

    cgst = 0.0
    sgst = 0.0
    igst = 0.0

    if company_gstin and customer_gstin and len(company_gstin) >= 2 and len(customer_gstin) >= 2:
        if company_gstin[:2] == customer_gstin[:2]:
            cgst = subtotal * 0.09
            sgst = subtotal * 0.09
        else:
            igst = subtotal * 0.18
    else:
        cgst = subtotal * 0.09
        sgst = subtotal * 0.09

    grand_total = subtotal + cgst + sgst + igst
    amount_in_words = amount_to_words(grand_total)

    data = {
        'settings': settings,
        'customer_name': record.get('customer_name', ''),
        'customer_address': record.get('customer_address', ''),
        'customer_phone': record.get('customer_phone', ''),
        'customer_gstin': record.get('customer_gstin', ''),
        'items': items_list,
        'subtotal': '%.2f' % subtotal,
        'cgst': '%.2f' % cgst,
        'sgst': '%.2f' % sgst,
        'igst': '%.2f' % igst,
        'grand_total': '%.2f' % grand_total,
        'amount_in_words': amount_in_words,
        'invoice_no': record.get('invoice_no', ''),
        'invoice_date': record.get('invoice_date', ''),
        'challan_no': record.get('challan_no', ''),
        'challan_date': record.get('challan_date', ''),
        'po_no': record.get('po_no', ''),
        'po_date': record.get('po_date', ''),
        'lr_no': record.get('lr_no', ''),
        'lr_date': record.get('lr_date', ''),
        'vehicle_no': record.get('vehicle_no', ''),
        'supply_date': record.get('supply_date', ''),
        'date': record.get('timestamp', datetime.now()).strftime('%d/%m/%Y'),
        'delivery_address': record.get('delivery_address', ''),
        'payment_terms': record.get('payment_terms', '')
    }

    html_out = template.render(data)
    
    # Ensure exports directory exists
    export_dir = "exports"
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
        
    filename = f"invoice_{sanitize_filename(record.get('customer_name', 'customer'))}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(export_dir, filename)
    
    HTML(string=html_out, base_url='.').write_pdf(filepath)
    return filepath
