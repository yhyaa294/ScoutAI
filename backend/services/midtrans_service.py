import midtransclient
import os
import uuid
from backend.schemas import PaymentResponse

# Initialize Snap API Client
server_key = os.getenv("MIDTRANS_SERVER_KEY")
client_key = os.getenv("MIDTRANS_CLIENT_KEY")

if not server_key or not client_key:
    # Fallback or dummy values to prevent crash during startup if keys aren't set
    # WARN: This means payment features won't work until env vars are set
    print("WARNING: Midtrans keys not found in environment variables.")
    server_key = "dummy_server_key"
    client_key = "dummy_client_key"

snap = midtransclient.Snap(
    is_production=False,
    server_key=server_key,
    client_key=client_key
)

def create_midtrans_transaction(order_id: str, amount: int, user_id: str) -> dict:
    """
    Creates a transaction token and redirect URL from Midtrans Snap API.
    """
    param = {
        "transaction_details": {
            "order_id": order_id,
            "gross_amount": amount
        },
        "credit_card":{
            "secure" : True
        },
        "customer_details": {
            "first_name": "User",
            "last_name": str(user_id),
            "email": "user@example.com", # In a real app, pass user's email
        }
    }

    transaction = snap.create_transaction(param)
    return transaction
