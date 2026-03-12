
# odoo_connector.py — Connect AI Employee to Odoo ERP
import os, xmlrpc.client
from dotenv import load_dotenv
from datetime import datetime
from pathlib import Path

load_dotenv()

VAULT = Path(os.getenv('VAULT_PATH'))
URL = os.getenv('ODOO_URL')
DB = os.getenv('ODOO_DB')
USERNAME = os.getenv('ODOO_USERNAME')
API_KEY = os.getenv('ODOO_API_KEY')

def get_odoo():
    common = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/common')
    uid = common.authenticate(DB, USERNAME, API_KEY, {})
    models = xmlrpc.client.ServerProxy(f'{URL}/xmlrpc/2/object')
    return uid, models

def create_invoice(customer_name: str, amount: float, description: str):
    try:
        uid, models = get_odoo()

        # Find or create customer
        partner_ids = models.execute_kw(DB, uid, API_KEY,
            'res.partner', 'search',
            [[['name', '=', customer_name]]])

        if not partner_ids:
            partner_id = models.execute_kw(DB, uid, API_KEY,
                'res.partner', 'create',
                [{'name': customer_name, 'customer_rank': 1}])
        else:
            partner_id = partner_ids[0]

        # Create invoice
        invoice_id = models.execute_kw(DB, uid, API_KEY,
            'account.move', 'create', [{
                'move_type': 'out_invoice',
                'partner_id': partner_id,
                'invoice_date': datetime.now().strftime('%Y-%m-%d'),
                'invoice_line_ids': [(0, 0, {
                    'name': description,
                    'quantity': 1,
                    'price_unit': amount,
                })]
            }])

        print(f'✅ Invoice created in Odoo! ID: {invoice_id}')
        log_odoo_action('create_invoice', f'Customer: {customer_name}, Amount: ${amount}', 'success')
        return invoice_id

    except Exception as e:
        print(f'❌ Error: {e}')
        log_odoo_action('create_invoice', str(e), 'error')
        return None

def get_invoices():
    try:
        uid, models = get_odoo()
        invoices = models.execute_kw(DB, uid, API_KEY,
            'account.move', 'search_read',
            [[['move_type', '=', 'out_invoice']]],
            {'fields': ['name', 'partner_id', 'amount_total', 'payment_state', 'invoice_date']})
        return invoices
    except Exception as e:
        print(f'❌ Error: {e}')
        return []

def log_odoo_action(action, details, status):
    log_dir = VAULT / 'Logs'
    log_dir.mkdir(exist_ok=True)
    log_file = log_dir / 'odoo_actions.md'
    with open(log_file, 'a') as f:
        f.write(f'\n## {datetime.now().strftime("%Y-%m-%d %H:%M")}\n')
        f.write(f'**Action**: {action}\n')
        f.write(f'**Details**: {details}\n')
        f.write(f'**Status**: {status}\n')
        f.write('---\n')

if __name__ == '__main__':
    print('Testing Odoo connection...')
    uid, models = get_odoo()
    print(f'✅ Connected to Odoo! User ID: {uid}')

    print('\nCreating test invoice...')
    invoice_id = create_invoice(
        customer_name='Test Client',
        amount=1500.00,
        description='Consulting Services — March 2026'
    )

    print('\nFetching all invoices...')
    invoices = get_invoices()
    print(f'Total invoices in Odoo: {len(invoices)}')
    for inv in invoices[:3]:
        print(f'  - {inv["name"]} | {inv["partner_id"][1]} | ${inv["amount_total"]} | {inv["payment_state"]}')
