from flask import Blueprint, request, jsonify
from datetime import datetime

payment_bp = Blueprint('payment', __name__)

@payment_bp.route('/process', methods=['POST'])
def process_payment():
    """Endpoint genérico para processar pagamentos"""
    try:
        data = request.get_json()
        
        # Validar dados recebidos
        if not data or 'amount' not in data:
            return jsonify({'error': 'Amount is required'}), 400
        
        amount = float(data['amount'])
        payment_method = data.get('method', 'pix')  # pix, credit_card, etc.
        order_items = data.get('items', [])
        customer_info = data.get('customer', {})
        
        # Aqui será implementada a lógica do gateway de pagamento escolhido
        # Por enquanto, retorna uma resposta simulada
        
        return jsonify({
            'success': True,
            'message': 'Payment gateway will be implemented soon',
            'payment_id': f'PAY_{int(datetime.now().timestamp())}',
            'amount': amount,
            'method': payment_method,
            'status': 'pending'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': 'Internal server error',
            'message': str(e)
        }), 500

@payment_bp.route('/status/<payment_id>', methods=['GET'])
def check_payment_status(payment_id):
    """Endpoint para verificar status do pagamento"""
    try:
        # Aqui será implementada a lógica para verificar o status
        return jsonify({
            'success': True,
            'payment_id': payment_id,
            'status': 'pending'  # pending, paid, failed, etc.
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@payment_bp.route('/webhook', methods=['POST'])
def payment_webhook():
    """Endpoint para receber notificações do gateway de pagamento"""
    try:
        data = request.get_json()
        
        # Log da notificação recebida
        print(f"Payment webhook received: {data}")
        
        # Aqui será implementada a lógica para processar webhooks
        
        return jsonify({'success': True, 'message': 'Webhook processed'}), 200
        
    except Exception as e:
        print(f"Error processing webhook: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@payment_bp.route('/test', methods=['GET'])
def test_payment():
    """Endpoint de teste para verificar se a API está funcionando"""
    return jsonify({
        'success': True,
        'message': 'Payment API is working',
        'timestamp': datetime.now().isoformat()
    })



import requests
from src.config import BSPAY_CLIENT_ID, BSPAY_SECRET_KEY, BSPAY_API_URL, BSPAY_ALLOWED_IP

@payment_bp.route("/pix/generate", methods=["POST"])
def generate_pix_qrcode():
    try:
        data = request.get_json()
        amount = data.get("amount")
        order_id = data.get("order_id")
        customer_name = data.get("customer_name")

        if not all([amount, order_id, customer_name]):
            return jsonify({"error": "Missing required fields: amount, order_id, customer_name"}), 400

        # Modo produção - usar API real da BSPay
        headers = {
            "client_id": BSPAY_CLIENT_ID,
            "client_secret": BSPAY_SECRET_KEY,
            "Content-Type": "application/json"
        }

        payload = {
            "amount": float(amount),
            "external_id": str(order_id),
            "postbackUrl": "https://webhook.site/unique-id",  # URL para webhook
            "payerQuestion": f"Pedido {order_id} - Burger Paulistano",
            "payer": {
                "name": customer_name,
                "document": "99999999999",  # CPF fictício para teste
                "email": "cliente@burgerpaulistano.com"
            }
        }

        response = requests.post(BSPAY_API_URL, headers=headers, json=payload)
        response.raise_for_status()

        pix_data = response.json()
        return jsonify({
            "success": True,
            "qrcode_image": pix_data.get("qrcode_image"),
            "qrcode_text": pix_data.get("qrcode_text"),
            "expires_at": pix_data.get("expires_at")
        })

    except requests.exceptions.RequestException as e:
        return jsonify({"success": False, "error": f"BSPay API error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"success": False, "error": f"Internal server error: {str(e)}"}), 500


