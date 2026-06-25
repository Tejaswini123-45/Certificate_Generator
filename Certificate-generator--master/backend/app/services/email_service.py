import requests
from app.config import get_settings
from typing import Optional

settings = get_settings()

class EmailService:
    """Handle email sending via AgentMail API"""
    
    def __init__(self):
        self.api_key = settings.agentmail_api_key
        self.from_email = settings.agentmail_from_email
        self.from_name = settings.agentmail_from_name
        self.base_url = "https://api.agentmail.io/v1"
    
    async def send_verification_email(
        self,
        to_email: str,
        participant_name: str,
        event_name: str,
        token: str
    ) -> bool:
        """Send certificate claim verification email"""
        
        verify_link = f"{settings.frontend_url}/verify?token={token}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background: linear-gradient(135deg, #7B2D8E, #A855F7); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
                .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
                .button {{ display: inline-block; background: #A855F7; color: white; padding: 15px 30px; text-decoration: none; border-radius: 8px; margin: 20px 0; font-weight: bold; }}
                .footer {{ text-align: center; margin-top: 20px; color: #666; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🎓 CertFlow AI</h1>
                    <p>Your Certificate is Ready!</p>
                </div>
                <div class="content">
                    <p>Hi <strong>{participant_name}</strong>,</p>
                    <p>Congratulations! Your certificate for <strong>{event_name}</strong> is ready to claim.</p>
                    <p>Click the button below to verify your email and download your certificate:</p>
                    <div style="text-align: center;">
                        <a href="{verify_link}" class="button">Claim Certificate</a>
                    </div>
                    <p><small>This link will expire in {settings.token_expiry_minutes} minutes.</small></p>
                    <p>If you didn't request this certificate, please ignore this email.</p>
                </div>
                <div class="footer">
                    <p>© 2024 CertFlow AI | Generate. Verify. Deliver.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        try:
            payload = {
                "from": {
                    "email": self.from_email,
                    "name": self.from_name
                },
                "to": [{"email": to_email, "name": participant_name}],
                "subject": f"Claim Your Certificate - {event_name}",
                "html": html_content,
                "text": f"Hi {participant_name}, your certificate for {event_name} is ready! Visit: {verify_link}"
            }
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(
                f"{self.base_url}/send",
                json=payload,
                headers=headers,
                timeout=30
            )
            
            return response.status_code == 200
            
        except Exception as e:
            print(f"AgentMail send error: {e}")
            return False
    
    async def send_resend_email(
        self,
        to_email: str,
        participant_name: str,
        event_name: str,
        token: str
    ) -> bool:
        """Resend verification email"""
        return await self.send_verification_email(
            to_email, participant_name, event_name, token
        )
