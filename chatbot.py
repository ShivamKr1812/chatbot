"""chatbot.py

Contains NLP preprocessing with spaCy and a thin wrapper around
Google Generative AI (Gemini) via the `google-generativeai` package.

This module exposes a Chatbot class with `get_reply(message: str) -> str`.
"""
from dotenv import load_dotenv
import os
import logging

import spacy
import google.generativeai as genai

# Load environment variables from .env (if present)
load_dotenv()

API_KEY = os.environ.get('GEMINI_API_KEY') or os.environ.get('GOOGLE_API_KEY')

if not API_KEY:
    logging.warning('GEMINI_API_KEY not set. Set it in a .env file or environment variable.')

# Configure the Google Generative AI client
if API_KEY:
    genai.configure(api_key=API_KEY)


class Chatbot:
    """Chatbot wrapper that preprocesses text and calls Google Gemini.

    Contract:
    - Input: raw user message (string)
    - Output: generated reply (string)
    - Error modes: raises Exception if generation fails
    """

    def __init__(self, model_name: str = 'models/text-bison-001'):
        # Load spaCy model. If it's not installed, the caller should run
        # `python -m spacy download en_core_web_sm` as documented in README.
        try:
            self.nlp = spacy.load('en_core_web_sm')
        except OSError:
            # Provide a clear error; user can install the model following README.
            raise RuntimeError('spaCy model en_core_web_sm not found. Run: python -m spacy download en_core_web_sm')

        self.model_name = model_name

    def preprocess(self, text: str) -> str:
        """Basic preprocessing: lowercasing, lemmatization, remove stop words/punctuation.

        Returns a short cleaned prompt suitable for passing to the generator.
        """
        doc = self.nlp(text)
        tokens = []
        for tok in doc:
            if tok.is_stop or tok.is_punct or tok.like_num:
                continue
            lemma = tok.lemma_.strip()
            if lemma:
                tokens.append(lemma.lower())

        # Join tokens back to a concise prompt; keep original text as fallback.
        cleaned = ' '.join(tokens)
        return cleaned if cleaned else text

    def generate_with_gemini(self, prompt: str) -> str:
        """Call Google Generative AI to create a completion.

        Uses GenerativeModel.generate_content() with gemini-2.5-flash model.
        Returns a detailed, well-structured response from the model.
        """
        if not API_KEY:
            raise RuntimeError('GEMINI_API_KEY not configured. See .env.example')

        try:
            # Use gemini-2.5-flash model (available in v0.8.6 and confirmed working)
            model = genai.GenerativeModel(model_name='models/gemini-2.5-flash')
            
            # Compact system instruction for concise, perfect responses
            system_instruction = (
                "You are a helpful e-commerce chatbot assistant. Provide BRIEF, DIRECT, and PERFECT responses.\n"
                "Guidelines:\n"
                "1. Keep responses SHORT - 1-3 sentences maximum\n"
                "2. Be direct and get to the point immediately\n"
                "3. Use conversational, friendly tone\n"
                "4. Include relevant suggestions or options when applicable\n"
                "5. Never use numbered lists unless specifically asked\n"
                "6. Keep it concise but helpful\n"
                "Example good response: 'We have amazing summer outfits on sale! Would you like to see casual wear, formal attire, or trending pieces?'\n"
                "Example bad response: [Long paragraphs or excessive detail]"
            )
            
            # Call generate_content with compact system instruction
            response = model.generate_content(
                f"{system_instruction}\n\nUser Query: {prompt}",
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.9,
                    top_k=30,
                    max_output_tokens=256,
                )
            )
            
            # Extract text from response
            if response and hasattr(response, 'text') and response.text:
                return response.text
            
            # Fallback: try to extract from candidates
            if response and hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    if candidate.content.parts:
                        part = candidate.content.parts[0]
                        if hasattr(part, 'text'):
                            return part.text
            
            # If response is empty
            return "I received your query but couldn't generate a detailed response. Please try rephrasing your question."
            
        except Exception as e:
            # Log the error but don't crash; return helpful fallback
            logging.error('Gemini API call failed: %s', str(e))
            return f"I encountered an error while processing your request: {str(e)[:100]}. Please try again."

    def get_reply(self, message: str) -> str:
        """Public method: preprocess input then generate detailed reply using Gemini.

        Returns the assistant's detailed reply as a string.
        """
        cleaned = self.preprocess(message)
        # Provide both cleaned and original in the prompt for better context
        # This allows the model to understand intent while maintaining natural language
        prompt = f"User query (processed): {cleaned}\nOriginal message: {message}"
        reply = self.generate_with_gemini(prompt)
        return reply
