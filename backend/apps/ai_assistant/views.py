import json
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.http import StreamingHttpResponse
from django.utils import timezone
from .models import ChatSession, ChatMessage
from .llm import AIProvider

class StreamChatView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        data = json.loads(request.body)
        message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not message:
            return StreamingHttpResponse('data: {"error": "Message is empty"}\n\n', status=400, content_type='text/event-stream')

        # Get or create chat session
        if session_id:
            try:
                session = ChatSession.objects.get(id=session_id, user=user, is_active=True)
            except ChatSession.DoesNotExist:
                session = ChatSession.objects.create(user=user)
        else:
            session = ChatSession.objects.create(user=user)

        # Save user message
        user_msg = ChatMessage.objects.create(session=session, role='user', content=message)

        # Get conversation history (last 10 messages)
        history = ChatMessage.objects.filter(session=session).order_by('created_at')[:10]
        messages_for_ai = [{"role": msg.role, "content": msg.content} for msg in history]

        # System prompt with patient context and disclaimer
        system_prompt = (
            f"You are MediZen AI, a helpful medication adherence assistant. "
            f"Patient: {user.get_full_name() or user.username}, "
            f"Age: {user.date_of_birth.year if user.date_of_birth else 'unknown'}, "
            f"Blood group: {user.blood_group or 'unknown'}. "
            f"Always include this disclaimer at the end of every response: "
            f"'⚠️ AI assistant does not replace professional medical advice. Consult your doctor.'"
        )

        ai_provider = AIProvider()

        def event_stream():
            full_response = ""
            try:
                for chunk in ai_provider.stream_chat(messages_for_ai, system_prompt):
                    full_response += chunk
                    # Send each chunk as an SSE event
                    yield f"data: {json.dumps({'token': chunk})}\n\n"
                # Save assistant message to DB
                ChatMessage.objects.create(session=session, role='assistant', content=full_response)
                yield f"data: {json.dumps({'done': True, 'session_id': session.id})}\n\n"
            except Exception as e:
                yield f"data: {json.dumps({'error': str(e)})}\n\n"

        response = StreamingHttpResponse(event_stream(), content_type='text/event-stream')
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response