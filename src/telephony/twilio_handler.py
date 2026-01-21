"""
Twilio integration for handling phone calls
"""
from typing import Optional
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather

from src.config import get_settings
from src.models import ConversationType


class TwilioHandler:
    """Handler for Twilio voice calls and SMS"""

    def __init__(self):
        self.settings = get_settings()
        self._init_client()

    def _init_client(self):
        """Initialize Twilio client"""
        if self.settings.twilio_account_sid and self.settings.twilio_auth_token:
            self.client = Client(
                self.settings.twilio_account_sid,
                self.settings.twilio_auth_token
            )
        else:
            self.client = None

    def create_greeting_response(self, conversation_id: str) -> str:
        """Create initial greeting TwiML response"""
        response = VoiceResponse()

        # Greeting message
        greeting = f"Thank you for calling {self.settings.business_name}. "
        greeting += "I'm your AI assistant and I can help you with hours, reservations, takeout orders, or menu questions. "
        greeting += "How can I help you today?"

        # Gather speech input
        gather = Gather(
            input='speech',
            action=f'/api/voice/process?conversation_id={conversation_id}',
            method='POST',
            speech_timeout='auto',
            language='en-US',
        )
        gather.say(greeting, voice='Polly.Joanna')

        response.append(gather)

        # If no input, prompt again
        response.say(
            "I didn't catch that. Please tell me how I can help you.",
            voice='Polly.Joanna'
        )
        response.redirect(f'/api/voice/welcome?conversation_id={conversation_id}')

        return str(response)

    def create_response_twiml(
        self,
        message: str,
        conversation_id: str,
        continue_conversation: bool = True
    ) -> str:
        """Create TwiML response with AI message"""
        response = VoiceResponse()

        if continue_conversation:
            # Gather more input after speaking
            gather = Gather(
                input='speech',
                action=f'/api/voice/process?conversation_id={conversation_id}',
                method='POST',
                speech_timeout='auto',
                language='en-US',
            )
            gather.say(message, voice='Polly.Joanna')
            response.append(gather)

            # Prompt if no input
            response.say(
                "Is there anything else I can help you with?",
                voice='Polly.Joanna'
            )
            response.redirect(f'/api/voice/welcome?conversation_id={conversation_id}')
        else:
            # End call
            response.say(message, voice='Polly.Joanna')
            response.say(
                f"Thank you for calling {self.settings.business_name}. Goodbye!",
                voice='Polly.Joanna'
            )
            response.hangup()

        return str(response)

    def create_transfer_twiml(self, message: str, transfer_number: str) -> str:
        """Create TwiML to transfer call to human"""
        response = VoiceResponse()

        response.say(message, voice='Polly.Joanna')
        response.say(
            "Please hold while I transfer you to a staff member.",
            voice='Polly.Joanna'
        )
        response.dial(transfer_number)

        return str(response)

    def create_error_twiml(self) -> str:
        """Create TwiML for error scenarios"""
        response = VoiceResponse()

        response.say(
            "I apologize, but I'm having trouble processing your request. "
            "Please try again or press 0 to speak with a staff member.",
            voice='Polly.Joanna'
        )

        gather = Gather(num_digits=1, action='/api/voice/menu')
        gather.say("Press any key to try again, or 0 for a staff member.")
        response.append(gather)

        return str(response)

    def send_sms(self, to: str, message: str) -> Optional[str]:
        """Send SMS message"""
        if not self.client:
            print("Twilio client not initialized")
            return None

        try:
            sms = self.client.messages.create(
                body=message,
                from_=self.settings.twilio_phone_number,
                to=to
            )
            return sms.sid
        except Exception as e:
            print(f"SMS send error: {e}")
            return None

    def send_summary_sms(
        self,
        to: str,
        customer_name: Optional[str],
        intent: str,
        summary: str
    ) -> Optional[str]:
        """Send conversation summary via SMS"""
        message = f"AI Agent Summary\n"
        message += f"Customer: {customer_name or 'Unknown'}\n"
        message += f"Intent: {intent}\n"
        message += f"Summary: {summary[:140]}..."  # Truncate for SMS

        return self.send_sms(to, message)

    def make_outbound_call(
        self,
        to: str,
        message: str,
        callback_url: Optional[str] = None
    ) -> Optional[str]:
        """Make outbound call (e.g., for order ready notifications)"""
        if not self.client:
            print("Twilio client not initialized")
            return None

        try:
            # Create TwiML for the call
            twiml = f'<Response><Say voice="Polly.Joanna">{message}</Say></Response>'

            call = self.client.calls.create(
                twiml=twiml,
                from_=self.settings.twilio_phone_number,
                to=to,
                status_callback=callback_url
            )
            return call.sid
        except Exception as e:
            print(f"Outbound call error: {e}")
            return None
