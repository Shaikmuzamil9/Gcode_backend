from fastapi import APIRouter, Request
from app.core.db_connection import get_db_connection
from app.core.request_helpers import get_param, require_params
from app.core.security_utils import generate_token

router = APIRouter()

@router.post("/forgot-password")
async def forgot_password(request: Request):
    email = await get_param(request, "email")

    require_params({
        "email": email
    })

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT id FROM users WHERE email=%s",
        (email,)
    )
    user = cursor.fetchone()

    if not user:
        return {
            "status": "error",
            "message": "Email not found"
        }

    reset_token = generate_token()

    cursor.execute(
        "UPDATE users SET reset_token=%s WHERE email=%s",
        (reset_token, email)
    )

    # Email sending intentionally skipped (same as many PHP backends)
    return {
        "status": "success",
        "message": "Password reset link generated",
        "reset_token": reset_token
    }
