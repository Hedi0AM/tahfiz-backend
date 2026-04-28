"""
Tahfiz AI — Payments Router

Handles the premium subscription payment flow using Tunisian gateways
(Flouci, D17).  Currently in sandbox mode — no real money moves.

Routes:
  - POST /payment/initiate         → start a payment, get a redirect URL
  - POST /payment/callback         → webhook called BY the gateway
  - GET  /payment/status/{txn}     → check payment status
  - POST /payment/simulate-success → dev tool to fake a success
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
import uuid
import models, schemas
from database import get_db
from routers.auth import get_current_user

router = APIRouter(prefix="/payment", tags=["Payments"])

# Pricing in Tunisian Dinars
PRICING = {
    "monthly": 19.99,
    "yearly": 149.99,
}


@router.post("/initiate")
def initiate_payment(
    payment_data: schemas.PaymentInitiate,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Start a payment flow. Creates a pending record and returns a URL.

    What goes in:  plan_type ('monthly'/'yearly'), gateway ('flouci'/'d17').
    What comes out: transaction_id, amount, payment_url to redirect to.
    """
    if current_user.is_premium:
        return {"status": "info", "message": "You are already a premium member!"}

    amount = PRICING.get(payment_data.plan_type)
    if amount is None:
        raise HTTPException(status_code=400, detail="Invalid plan type.")

    # Generate a unique transaction ID
    transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"

    # Save a pending payment record
    payment = models.Payment(
        user_id=current_user.id,
        transaction_id=transaction_id,
        amount=amount,
        status="pending",
        plan_type=payment_data.plan_type,
        gateway=payment_data.gateway,
        created_at=datetime.now()
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    return {
        "status": "success",
        "transaction_id": transaction_id,
        "amount": amount,
        "currency": "TND",
        "payment_url": f"https://sandbox.flouci.com/pay/{transaction_id}",
        "message": "Redirect user to payment_url"
    }


@router.post("/callback")
def payment_callback(
    callback_data: schemas.PaymentCallback,
    db: Session = Depends(get_db)
):
    """
    Webhook called BY the payment gateway after the user pays.
    If status is 'completed', upgrades the user to premium.

    What goes in:  transaction_id, status ('completed'/'failed').
    What comes out: Confirmation message.
    """
    payment = db.query(models.Payment).filter(
        models.Payment.transaction_id == callback_data.transaction_id
    ).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Transaction not found")

    payment.status = callback_data.status
    if callback_data.status == "completed":
        user = db.query(models.User).filter(models.User.id == payment.user_id).first()
        if user:
            user.is_premium = True
    db.commit()
    return {"status": "success", "message": f"Payment {callback_data.status}"}


@router.get("/status/{transaction_id}")
def check_payment_status(
    transaction_id: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Check the current status of a payment.

    What goes in:  transaction_id (URL path).
    What comes out: Payment details including status.
    """
    payment = db.query(models.Payment).filter(
        models.Payment.transaction_id == transaction_id,
        models.Payment.user_id == current_user.id
    ).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return {
        "transaction_id": payment.transaction_id,
        "amount": payment.amount,
        "currency": payment.currency,
        "status": payment.status,
        "plan_type": payment.plan_type,
        "created_at": payment.created_at.isoformat() if payment.created_at else None,
    }


@router.post("/simulate-success/{transaction_id}")
def simulate_success(
    transaction_id: str,
    current_user: models.User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Dev helper: instantly unlock premium without a real payment.

    What goes in:  transaction_id (URL path).
    What comes out: Confirmation that premium is unlocked.
    """
    payment = db.query(models.Payment).filter(
        models.Payment.transaction_id == transaction_id,
        models.Payment.user_id == current_user.id
    ).first()
    if not payment:
        raise HTTPException(status_code=404, detail="Transaction not found")

    payment.status = "completed"
    current_user.is_premium = True
    db.commit()
    return {"status": "success", "message": "Premium unlocked! 🎉", "is_premium": True}
