"""
Notification service for sending summaries to phone, email, and POS
"""
import json
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
import httpx

from src.config import get_settings
from src.models import ConversationSummary, Notification, NotificationType
from src.telephony.twilio_handler import TwilioHandler


class NotificationService:
    """Service for sending notifications via email, SMS, webhook, and POS"""

    def __init__(self):
        self.settings = get_settings()
        self.twilio = TwilioHandler()

    async def send_all_notifications(self, summary: ConversationSummary) -> list[Notification]:
        """Send notifications to all configured channels"""
        notifications = []

        # Send email notification
        if self.settings.notification_email:
            email_notif = await self.send_email_notification(summary)
            notifications.append(email_notif)

        # Send SMS notification
        if self.settings.sms_notification_number:
            sms_notif = await self.send_sms_notification(summary)
            notifications.append(sms_notif)

        # Send to n8n webhook
        if self.settings.n8n_webhook_url:
            webhook_notif = await self.send_n8n_webhook(summary)
            notifications.append(webhook_notif)

        # Send to POS if order
        if summary.order and self.settings.pos_webhook_url:
            pos_notif = await self.send_pos_notification(summary)
            notifications.append(pos_notif)

        return notifications

    async def send_email_notification(self, summary: ConversationSummary) -> Notification:
        """Send email notification with conversation summary"""
        notification = Notification(
            type=NotificationType.EMAIL,
            recipient=self.settings.notification_email,
            subject=f"AI Agent: {summary.detected_intent.value.replace('_', ' ').title()} - {summary.customer_name or 'Customer'}",
            message="",
        )

        # Build email body
        html_body = self._build_email_html(summary)
        text_body = self._build_email_text(summary)

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = notification.subject
            msg['From'] = self.settings.smtp_user
            msg['To'] = self.settings.notification_email

            msg.attach(MIMEText(text_body, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))

            if self.settings.smtp_user and self.settings.smtp_password:
                with smtplib.SMTP(self.settings.smtp_host, self.settings.smtp_port) as server:
                    server.starttls()
                    server.login(self.settings.smtp_user, self.settings.smtp_password)
                    server.send_message(msg)

                notification.success = True
            else:
                # Demo mode - just log
                print(f"[DEMO] Email would be sent to {notification.recipient}")
                notification.success = True

        except Exception as e:
            print(f"Email notification error: {e}")
            notification.success = False
            notification.message = str(e)

        return notification

    def _build_email_html(self, summary: ConversationSummary) -> str:
        """Build HTML email body"""
        action_html = ""
        if summary.action_required:
            action_html = f"""
            <div style="background-color: #fff3cd; border: 1px solid #ffc107; padding: 15px; border-radius: 5px; margin: 15px 0;">
                <strong>⚠️ Action Required:</strong> {summary.action_description}
            </div>
            """

        reservation_html = ""
        if summary.reservation:
            res = summary.reservation
            reservation_html = f"""
            <div style="background-color: #d4edda; border: 1px solid #28a745; padding: 15px; border-radius: 5px; margin: 15px 0;">
                <h3>📅 Reservation Details</h3>
                <p><strong>Confirmation:</strong> {res.confirmation_code}</p>
                <p><strong>Party Size:</strong> {res.party_size} people</p>
                <p><strong>Date:</strong> {res.date}</p>
                <p><strong>Time:</strong> {res.time}</p>
                {f'<p><strong>Special Requests:</strong> {res.special_requests}</p>' if res.special_requests else ''}
            </div>
            """

        order_html = ""
        if summary.order:
            order = summary.order
            items_html = "".join([
                f"<li>{item.quantity}x {item.name} - ${item.price * item.quantity:.2f}</li>"
                for item in order.items
            ])
            order_html = f"""
            <div style="background-color: #cce5ff; border: 1px solid #007bff; padding: 15px; border-radius: 5px; margin: 15px 0;">
                <h3>🍕 Takeout Order</h3>
                <p><strong>Confirmation:</strong> {order.confirmation_code}</p>
                <p><strong>Pickup Time:</strong> {order.pickup_time or 'ASAP'}</p>
                <ul>{items_html}</ul>
                <p><strong>Subtotal:</strong> ${order.subtotal:.2f}</p>
                <p><strong>Tax:</strong> ${order.tax:.2f}</p>
                <p><strong>Total:</strong> ${order.total:.2f}</p>
            </div>
            """

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #4a90d9; color: white; padding: 20px; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #f9f9f9; padding: 20px; border: 1px solid #ddd; }}
                .footer {{ background-color: #eee; padding: 15px; text-align: center; font-size: 12px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🤖 AI Agent Conversation Summary</h1>
                </div>
                <div class="content">
                    <p><strong>Type:</strong> {summary.conversation_type.value.replace('_', ' ').title()}</p>
                    <p><strong>Customer:</strong> {summary.customer_name or 'Unknown'}</p>
                    <p><strong>Phone:</strong> {summary.customer_phone or 'Not provided'}</p>
                    <p><strong>Intent:</strong> {summary.detected_intent.value.replace('_', ' ').title()}</p>
                    <p><strong>Time:</strong> {summary.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</p>

                    {action_html}

                    <h3>Summary</h3>
                    <p>{summary.summary}</p>

                    {reservation_html}
                    {order_html}
                </div>
                <div class="footer">
                    <p>This summary was automatically generated by the AI Phone & Chat Agent</p>
                    <p>{self.settings.business_name}</p>
                </div>
            </div>
        </body>
        </html>
        """

    def _build_email_text(self, summary: ConversationSummary) -> str:
        """Build plain text email body"""
        text = f"""
AI Agent Conversation Summary
=============================

Type: {summary.conversation_type.value.replace('_', ' ').title()}
Customer: {summary.customer_name or 'Unknown'}
Phone: {summary.customer_phone or 'Not provided'}
Intent: {summary.detected_intent.value.replace('_', ' ').title()}
Time: {summary.timestamp.strftime('%Y-%m-%d %H:%M:%S')}

"""
        if summary.action_required:
            text += f"⚠️ ACTION REQUIRED: {summary.action_description}\n\n"

        text += f"Summary:\n{summary.summary}\n\n"

        if summary.reservation:
            res = summary.reservation
            text += f"""
Reservation Details:
- Confirmation: {res.confirmation_code}
- Party Size: {res.party_size}
- Date: {res.date}
- Time: {res.time}
"""
            if res.special_requests:
                text += f"- Special Requests: {res.special_requests}\n"

        if summary.order:
            order = summary.order
            text += f"""
Takeout Order:
- Confirmation: {order.confirmation_code}
- Pickup Time: {order.pickup_time or 'ASAP'}
- Items:
"""
            for item in order.items:
                text += f"  - {item.quantity}x {item.name}: ${item.price * item.quantity:.2f}\n"
            text += f"- Total: ${order.total:.2f}\n"

        text += f"\n---\nThis summary was automatically generated by the AI Agent\n{self.settings.business_name}"

        return text

    async def send_sms_notification(self, summary: ConversationSummary) -> Notification:
        """Send SMS notification"""
        notification = Notification(
            type=NotificationType.SMS,
            recipient=self.settings.sms_notification_number,
            message="",
        )

        # Build concise SMS message
        message = f"🤖 AI Agent: "
        message += f"{summary.detected_intent.value.replace('_', ' ').title()} "
        message += f"from {summary.customer_name or 'Customer'}"

        if summary.action_required:
            message += f" [ACTION NEEDED]"

        if summary.reservation:
            message += f" Res: {summary.reservation.party_size}ppl {summary.reservation.date} {summary.reservation.time}"

        if summary.order:
            message += f" Order: ${summary.order.total:.2f}"

        notification.message = message

        # Send via Twilio
        sid = self.twilio.send_sms(notification.recipient, message)
        notification.success = sid is not None

        return notification

    async def send_n8n_webhook(self, summary: ConversationSummary) -> Notification:
        """Send data to n8n webhook"""
        notification = Notification(
            type=NotificationType.WEBHOOK,
            recipient=self.settings.n8n_webhook_url,
            message="n8n webhook",
        )

        payload = {
            "event": "conversation_summary",
            "conversation_id": summary.conversation_id,
            "conversation_type": summary.conversation_type.value,
            "customer_name": summary.customer_name,
            "customer_phone": summary.customer_phone,
            "detected_intent": summary.detected_intent.value,
            "summary": summary.summary,
            "action_required": summary.action_required,
            "action_description": summary.action_description,
            "timestamp": summary.timestamp.isoformat(),
        }

        if summary.reservation:
            payload["reservation"] = {
                "confirmation_code": summary.reservation.confirmation_code,
                "party_size": summary.reservation.party_size,
                "date": summary.reservation.date,
                "time": summary.reservation.time,
                "special_requests": summary.reservation.special_requests,
            }

        if summary.order:
            payload["order"] = {
                "confirmation_code": summary.order.confirmation_code,
                "items": [
                    {
                        "name": item.name,
                        "quantity": item.quantity,
                        "price": item.price,
                    }
                    for item in summary.order.items
                ],
                "subtotal": summary.order.subtotal,
                "tax": summary.order.tax,
                "total": summary.order.total,
                "pickup_time": summary.order.pickup_time,
            }

        notification.data = payload

        try:
            async with httpx.AsyncClient() as client:
                headers = {}
                if self.settings.n8n_api_key:
                    headers["Authorization"] = f"Bearer {self.settings.n8n_api_key}"

                response = await client.post(
                    self.settings.n8n_webhook_url,
                    json=payload,
                    headers=headers,
                    timeout=10.0
                )
                notification.success = response.status_code in [200, 201, 204]
        except Exception as e:
            print(f"n8n webhook error: {e}")
            notification.success = False

        return notification

    async def send_pos_notification(self, summary: ConversationSummary) -> Notification:
        """Send order to POS system"""
        notification = Notification(
            type=NotificationType.POS,
            recipient=self.settings.pos_webhook_url,
            message="POS order submission",
        )

        if not summary.order:
            notification.success = False
            return notification

        order = summary.order
        payload = {
            "source": "ai_agent",
            "order_type": "takeout",
            "confirmation_code": order.confirmation_code,
            "customer": {
                "name": summary.customer_name,
                "phone": summary.customer_phone,
            },
            "items": [
                {
                    "id": item.menu_item_id,
                    "name": item.name,
                    "quantity": item.quantity,
                    "unit_price": item.price,
                    "total": item.price * item.quantity,
                    "special_instructions": item.special_instructions,
                }
                for item in order.items
            ],
            "subtotal": order.subtotal,
            "tax": order.tax,
            "total": order.total,
            "pickup_time": order.pickup_time,
            "special_instructions": order.special_instructions,
            "created_at": order.created_at.isoformat(),
        }

        notification.data = payload

        try:
            async with httpx.AsyncClient() as client:
                headers = {"Content-Type": "application/json"}
                if self.settings.pos_api_key:
                    headers["Authorization"] = f"Bearer {self.settings.pos_api_key}"

                response = await client.post(
                    self.settings.pos_webhook_url,
                    json=payload,
                    headers=headers,
                    timeout=10.0
                )
                notification.success = response.status_code in [200, 201, 204]
        except Exception as e:
            print(f"POS notification error: {e}")
            notification.success = False

        return notification
