import json
import requests
from rest_framework import generics
from django.http import JsonResponse
from django.views import View
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from .models import InteractionData
from serializers import InteractionDataSerializer
 
# --- Search Engine API Integration ---
import http.client
import json
 
def call_search_api(query):
    conn = http.client.HTTPSConnection("google.serper.dev")
    payload = json.dumps({
    "q": query,
    "num": 5 # number of searches, can modify to be more.
    })
    headers = {
    'X-API-KEY': 'ba52f8707df44c641cf0361b0fd3ac26c7cb520d',
    'Content-Type': 'application/json'
    }
    conn.request("POST", "/search", payload, headers)
    res = conn.getresponse()
    data = res.read()
    search_results = json.loads(data.decode("utf-8"))
    return search_results

# --- Mixtral API Integration ---

# This is a conceptual function. Replace with a real API client.
def get_mixtral_response(prompt):
    # This is a placeholder; you would call the Mixtral API here
    mixtral_api_url = "https://api.mistral.ai/v1/chat/completions"
    headers = {"Authorization": "Bearer ZKzcr24UM9Rja5sXNZTxyxaEFYQzhBCX", # My bearer token key.
               "Content-Type": "application/json"}
    payload = {
        "model": "mixtral-8x7b-instruct",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 1.5,
        "stream": True,
        "max_tokens": 50, # Set to null for default complete thought generative context. Set number will limit the conversation to the set number (eg. 100 means, roughly, user prompt of 50 means model will return 50 tokens enven if response is not completed.)
    }
    
    # Use a real API call here
    try:
        response = requests.post(mixtral_api_url, headers=headers, json=payload)
        response.raise_for_status()  # Raises an exception for bad responses (4xx or 5xx)
        return response.json()['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        # Handle API errors gracefully
        return f"Error from Mixtral API: {e}"

# --- The Class-Based View ---

# Data user view frontend
class InteractionDataAPIView(generics.ListCreateAPIView):
    queryset = InteractionData.objects.all()
    serializer_class = InteractionDataSerializer

# Data retrieve update and destroy
class InteractionDataRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = InteractionData.objects.all()
    serializer_class = InteractionDataSerializer

@method_decorator(csrf_exempt, name='dispatch')
class MixtralRecommendationView(View):
    """
    A class-based view to handle music recommendation requests.
    """
    def post(self, request, *args, **kwargs):
        # Handles POST requests to the API endpoint.
        try:
            # 1. Decode the JSON body from the request.
            data = json.loads(request.body)
            user_prompt = data.get("prompt")
            
            # Check if the 'prompt' field exists.
            if not user_prompt:
                return JsonResponse({"error": "Prompt not provided."}, status=400)
            
	
            # 2. Add to the initial prompt to make the search more specific.
            # Here, we prepend a phrase to guide the search engine.
	    # Think of a better specific pre pended phrase for the search.
            pre_pended_phrase = "what is a song that reflects the emotion of:"
            search_query = f"{pre_pended_phrase} {user_prompt}"

            # 3. Call the external search API with the new, combined query.
            search_results = call_search_api(search_query)
            
            # 4. Construct a system prompt for the AI to guide its response.
            system_role = "You are a music recommendation AI. The user is describing a feeling they want in a song. Your task is to recommend a song and artist based on the provided comments and the user's feelings. If the comments do not contain a song and artist, do not invent one."
            
            # Format the search results into a clean string.
            context_string = "\n".join([f"Comment: {r.get('snippet', 'N/A')}" for r in search_results])
            
            # 5. Construct the full message list for the AI.
            # This is the crucial part that directly maps to the Mistral API 'messages' field.
            messages = [
                {"role": "system", "content": "You are a music recommendation AI. The user is describing a feeling they want in a song. Your task is to recommend a song and artist based on the provided comments and the user's feelings. If the comments do not contain a song and artist, do not invent one."},
                {"role": "user", "content": f"User's feeling: \"{user_prompt}\"\nHere are relevant comments from music forums and social media:\n{context_string}"}
            ]
            
            # 6. Call the Mixtral API with the final, augmented prompt.
            mixtral_response = get_mixtral_response(messages)
            
            # --- Save the data to the database ---
            InteractionData.objects.create(
                user_prompts=user_prompt,
                llm_responses=mixtral_response
            )

            # 7. Return the AI's recommendation as a JSON response.
            return JsonResponse({"recommendation": mixtral_response})
            
        except json.JSONDecodeError:
            return JsonResponse({"error": "Invalid JSON"}, status=400)
    
    def get(self, request, *args, **kwargs):
        """
        Handles GET requests and explicitly disallows them.
        """
        return JsonResponse({"error": "Only POST requests are allowed"}, status=405)


