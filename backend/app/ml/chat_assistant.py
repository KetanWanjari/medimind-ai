"""Healthcare Chat Assistant ML Module.

This module provides a conversational AI for healthcare education questions.
IMPORTANT: This assistant provides general health information only.
It NEVER diagnoses, prescribes, or replaces professional medical advice.
"""
import logging
import re
from datetime import datetime, timezone
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class IntentType(str, Enum):
    """Types of user intents."""
    SYMPTOM_INQUIRY = "symptom_inquiry"
    CONDITION_INFO = "condition_info"
    MEDICATION_INFO = "medication_info"
    TREATMENT_INFO = "treatment_info"
    PREVENTION_INFO = "prevention_info"
    LIFESTYLE_ADVICE = "lifestyle_advice"
    EMERGENCY_GUIDANCE = "emergency_guidance"
    APPOINTMENT_GUIDANCE = "appointment_guidance"
    GENERAL_HEALTH = "general_health"
    UNSUPPORTED = "unsupported"


class RiskLevel(str, Enum):
    """Risk levels for responses."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"


@dataclass
class ChatMessage:
    """A chat message."""
    role: str  # 'user' or 'assistant'
    content: str
    timestamp: datetime
    metadata: Dict[str, Any] = None

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


@dataclass
class ChatResponse:
    """Chat assistant response."""
    response: str
    intent: IntentType
    risk_level: RiskLevel
    disclaimer: str
    suggested_actions: List[str]
    resources: List[Dict[str, str]]
    requires_professional_consultation: bool
    model_version: str
    generated_at: datetime


class HealthcareChatAssistant:
    """Healthcare educational chat assistant."""

    MODEL_VERSION = "1.0.0"

    # Emergency keywords that trigger immediate referral
    EMERGENCY_KEYWORDS = [
        "chest pain", "heart attack", "stroke", "can't breathe", "difficulty breathing",
        "unconscious", "seizure", "severe bleeding", "suicide", "overdose",
        "poisoning", "anaphylaxis", "severe allergic", "head injury", "broken bone",
        "severe burn", "choking", "drowning", "pregnant bleeding", "labor",
    ]

    # High-risk keywords that suggest urgent care
    HIGH_RISK_KEYWORDS = [
        "severe pain", "high fever", "persistent vomiting", "blood in stool",
        "blood in urine", "sudden vision", "sudden weakness", "numbness",
        "confusion", "severe headache", "stiff neck", "rash with fever",
    ]

    # Disclaimers by risk level
    DISCLAIMERS = {
        RiskLevel.LOW: (
            "This information is for general educational purposes only and should not "
            "replace professional medical advice. Please consult a healthcare provider "
            "for personalized medical guidance."
        ),
        RiskLevel.MEDIUM: (
            "This information is for educational purposes only. Your symptoms may require "
            "medical evaluation. Please consider contacting a healthcare provider or "
            "urgent care for proper assessment."
        ),
        RiskLevel.HIGH: (
            "IMPORTANT: Your symptoms may indicate a condition requiring prompt medical "
            "attention. Please contact a healthcare provider immediately or visit urgent "
            "care. This AI cannot provide medical diagnosis or treatment."
        ),
        RiskLevel.EMERGENCY: (
            "🚨 MEDICAL EMERGENCY: Call 911 (or your local emergency number) immediately! "
            "This AI cannot provide emergency medical care. Do not delay seeking emergency "
            "treatment based on this response."
        ),
    }

    # Knowledge base for common health topics
    KNOWLEDGE_BASE = {
        "fever": {
            "info": "Fever (temperature ≥100.4°F/38°C) is usually a sign your body is fighting an infection.",
            "when_to_seek_care": "Seek care if fever >103°F (39.4°C), lasts >3 days, or accompanied by severe symptoms.",
            "self_care": "Rest, stay hydrated, use fever reducers as directed.",
        },
        "cold": {
            "info": "Common colds are viral infections causing runny nose, cough, sore throat.",
            "when_to_seek_care": "See a doctor if symptoms worsen after 10 days, high fever, or difficulty breathing.",
            "self_care": "Rest, fluids, OTC symptom relief, humidifier.",
        },
        "headache": {
            "info": "Headaches can be tension, migraine, cluster, or secondary to other conditions.",
            "when_to_seek_care": "Seek immediate care for sudden severe headache, headache with fever/stiff neck, or after head injury.",
            "self_care": "Rest, hydration, stress management, OTC pain relievers as directed.",
        },
        "back_pain": {
            "info": "Back pain is common and often improves with self-care.",
            "when_to_seek_care": "See a doctor for pain with numbness/weakness in legs, bowel/bladder changes, or after trauma.",
            "self_care": "Stay active, heat/ice, OTC pain relievers, good posture.",
        },
        "anxiety": {
            "info": "Anxiety is a normal stress response but can become a disorder if persistent.",
            "when_to_seek_care": "Consult a professional if anxiety interferes with daily life, causes panic attacks, or includes suicidal thoughts.",
            "self_care": "Exercise, mindfulness, regular sleep, limit caffeine, therapy.",
        },
        "depression": {
            "info": "Depression is a treatable medical condition affecting mood and function.",
            "when_to_seek_care": "Seek help if persistent sadness >2 weeks, loss of interest, or suicidal thoughts.",
            "self_care": "Professional therapy, medication if prescribed, exercise, social support.",
        },
        "diabetes": {
            "info": "Diabetes affects blood sugar regulation. Type 1 is autoimmune; Type 2 is often lifestyle-related.",
            "when_to_seek_care": "Regular monitoring needed. Seek care for very high/low blood sugar, ketones, or complications.",
            "self_care": "Diet, exercise, medication adherence, blood sugar monitoring, regular checkups.",
        },
        "hypertension": {
            "info": "High blood pressure (≥130/80) increases heart disease and stroke risk.",
            "when_to_seek_care": "Emergency if >180/120 with symptoms. Regular monitoring and follow-up essential.",
            "self_care": "Low-sodium diet, exercise, weight management, limit alcohol, medication adherence.",
        },
    }

    # Reputable health resources
    RESOURCES = {
        "general": [
            {"name": "CDC", "url": "https://www.cdc.gov"},
            {"name": "NIH", "url": "https://www.nih.gov"},
            {"name": "Mayo Clinic", "url": "https://www.mayoclinic.org"},
            {"name": "MedlinePlus", "url": "https://medlineplus.gov"},
        ],
        "emergency": [
            {"name": "Emergency Services", "url": "tel:911"},
            {"name": "Poison Control", "url": "tel:1-800-222-1222"},
            {"name": "Suicide & Crisis Lifeline", "url": "tel:988"},
        ],
    }

    def __init__(self):
        self.conversation_history: List[ChatMessage] = []

    def classify_intent(self, message: str) -> Tuple[IntentType, RiskLevel]:
        """Classify user intent and assess risk level."""
        message_lower = message.lower()

        # Check for emergency keywords
        for keyword in self.EMERGENCY_KEYWORDS:
            if keyword in message_lower:
                return IntentType.EMERGENCY_GUIDANCE, RiskLevel.EMERGENCY

        # Check for high-risk keywords
        for keyword in self.HIGH_RISK_KEYWORDS:
            if keyword in message_lower:
                return IntentType.SYMPTOM_INQUIRY, RiskLevel.HIGH

        # Classify intent based on patterns
        if any(word in message_lower for word in ["symptom", "feel", "pain", "hurt", "sick", "nausea", "dizzy"]):
            return IntentType.SYMPTOM_INQUIRY, RiskLevel.MEDIUM
        elif any(word in message_lower for word in ["what is", "condition", "disease", "disorder", "diagnosis"]):
            return IntentType.CONDITION_INFO, RiskLevel.LOW
        elif any(word in message_lower for word in ["medication", "drug", "prescription", "pill", "dosage", "side effect"]):
            return IntentType.MEDICATION_INFO, RiskLevel.MEDIUM
        elif any(word in message_lower for word in ["treatment", "therapy", "cure", "surgery", "procedure"]):
            return IntentType.TREATMENT_INFO, RiskLevel.MEDIUM
        elif any(word in message_lower for word in ["prevent", "prevention", "avoid", "reduce risk", "screening"]):
            return IntentType.PREVENTION_INFO, RiskLevel.LOW
        elif any(word in message_lower for word in ["diet", "exercise", "lifestyle", "sleep", "stress", "weight"]):
            return IntentType.LIFESTYLE_ADVICE, RiskLevel.LOW
        elif any(word in message_lower for word in ["appointment", "doctor", "see a doctor", "specialist", "referral"]):
            return IntentType.APPOINTMENT_GUIDANCE, RiskLevel.LOW
        elif any(word in message_lower for word in ["health", "wellness", "wellbeing", "healthy"]):
            return IntentType.GENERAL_HEALTH, RiskLevel.LOW

        return IntentType.UNSUPPORTED, RiskLevel.LOW

    def generate_response(self, message: str) -> ChatResponse:
        """Generate a response to a user message."""
        intent, risk_level = self.classify_intent(message)

        # Get disclaimer for risk level
        disclaimer = self.DISCLAIMERS[risk_level]

        # Generate response based on intent and risk
        response_text = self._generate_response_text(message, intent, risk_level)

        # Get suggested actions
        suggested_actions = self._get_suggested_actions(intent, risk_level)

        # Get relevant resources
        resources = self._get_resources(intent, risk_level)

        # Determine if professional consultation required
        requires_consultation = risk_level in [RiskLevel.MEDIUM, RiskLevel.HIGH, RiskLevel.EMERGENCY]

        # Store in conversation history
        self.conversation_history.append(ChatMessage(
            role="user",
            content=message,
            timestamp=datetime.now(timezone.utc),
            metadata={"intent": intent.value, "risk_level": risk_level.value}
        ))
        self.conversation_history.append(ChatMessage(
            role="assistant",
            content=response_text,
            timestamp=datetime.now(timezone.utc),
            metadata={"intent": intent.value, "risk_level": risk_level.value}
        ))

        return ChatResponse(
            response=response_text,
            intent=intent,
            risk_level=risk_level,
            disclaimer=disclaimer,
            suggested_actions=suggested_actions,
            resources=resources,
            requires_professional_consultation=requires_consultation,
            model_version=self.MODEL_VERSION,
            generated_at=datetime.now(timezone.utc),
        )

    def _generate_response_text(self, message: str, intent: IntentType, risk_level: RiskLevel) -> str:
        """Generate response text based on intent and risk level."""
        message_lower = message.lower()

        # Handle emergency
        if risk_level == RiskLevel.EMERGENCY:
            return (
                "🚨 This sounds like a medical emergency. Please call 911 (or your local emergency number) "
                "IMMEDIATELY. Do not wait. Emergency medical services can provide life-saving care en route "
                "to the hospital."
            )

        # Handle high risk
        if risk_level == RiskLevel.HIGH:
            return (
                "Your symptoms may indicate a serious condition requiring prompt medical attention. "
                "Please contact a healthcare provider immediately or visit an urgent care/emergency department. "
                "I cannot provide a medical diagnosis, but based on what you've described, "
                "this warrants professional evaluation."
            )

        # Handle specific health topics from knowledge base
        for topic, info in self.KNOWLEDGE_BASE.items():
            if topic in message_lower:
                response = f"{info['info']}\n\n"
                if risk_level != RiskLevel.LOW:
                    response += f"⚠️ {info['when_to_seek_care']}\n\n"
                response += f"General self-care: {info['self_care']}\n\n"
                response += "Note: This is general information. Your specific situation may vary. "
                response += "Please consult a healthcare provider for personalized advice."
                return response

        # Generic responses by intent
        responses = {
            IntentType.SYMPTOM_INQUIRY: (
                "I understand you're experiencing symptoms. While I can provide general health information, "
                "I cannot diagnose medical conditions. Symptoms can have many causes, and proper evaluation "
                "requires a healthcare professional who can take a history, perform an exam, and order tests if needed. "
                "Please consider scheduling an appointment with a healthcare provider for proper assessment."
            ),
            IntentType.CONDITION_INFO: (
                "I can provide general information about health conditions. For accurate, up-to-date information "
                "about specific conditions, I recommend consulting reputable sources like the CDC, NIH, or Mayo Clinic. "
                "Remember that medical information changes over time, and individual cases vary significantly."
            ),
            IntentType.MEDICATION_INFO: (
                "I can provide general information about medications, but I cannot give specific medical advice "
                "about dosages, interactions, or whether a medication is right for you. Please consult your "
                "prescribing doctor or pharmacist for medication-specific questions. They have access to your "
                "full medical history and can provide personalized guidance."
            ),
            IntentType.TREATMENT_INFO: (
                "Treatment options vary based on individual factors including diagnosis, severity, medical history, "
                "and preferences. A healthcare provider can discuss the benefits, risks, and alternatives for your "
                "specific situation. I recommend discussing treatment options with your doctor."
            ),
            IntentType.PREVENTION_INFO: (
                "Prevention is key to maintaining good health! Regular check-ups, screenings, vaccinations, "
                "and healthy lifestyle choices can help prevent many conditions. Your doctor can recommend "
                "age-appropriate screenings and preventive measures based on your risk factors."
            ),
            IntentType.LIFESTYLE_ADVICE: (
                "Healthy lifestyle choices form the foundation of good health: balanced nutrition, regular "
                "physical activity, adequate sleep, stress management, and avoiding harmful substances. "
                "Small, sustainable changes often have the biggest impact. A healthcare provider or registered "
                "dietitian can help create a personalized plan."
            ),
            IntentType.APPOINTMENT_GUIDANCE: (
                "It's great that you're considering seeing a healthcare provider! For urgent concerns, "
                "consider urgent care or emergency services. For non-urgent issues, schedule with your "
                "primary care provider. They can refer you to specialists if needed. Telehealth options "
                "may also be available for certain types of visits."
            ),
            IntentType.GENERAL_HEALTH: (
                "Maintaining good health involves multiple factors: regular preventive care, healthy habits, "
                "and knowing when to seek medical attention. Your healthcare team is your best resource for "
                "personalized guidance. Is there a specific health topic you'd like general information about?"
            ),
            IntentType.UNSUPPORTED: (
                "I'm here to help with general health education questions. I can provide information about "
                "common health topics, symptoms, conditions, prevention, and when to seek care. However, "
                "I cannot diagnose, prescribe, or replace professional medical advice. "
                "What health topic can I help you learn about today?"
            ),
        }

        return responses.get(intent, responses[IntentType.UNSUPPORTED])

    def _get_suggested_actions(self, intent: IntentType, risk_level: RiskLevel) -> List[str]:
        """Get suggested actions based on intent and risk."""
        if risk_level == RiskLevel.EMERGENCY:
            return [
                "Call 911 (or local emergency number) immediately",
                "Do not drive yourself to the hospital",
                "Have someone stay with you if possible",
            ]
        elif risk_level == RiskLevel.HIGH:
            return [
                "Contact a healthcare provider immediately",
                "Visit urgent care or emergency department",
                "Do not ignore worsening symptoms",
            ]
        elif risk_level == RiskLevel.MEDIUM:
            return [
                "Schedule an appointment with a healthcare provider",
                "Monitor symptoms and note any changes",
                "Seek care sooner if symptoms worsen",
            ]

        # Low risk actions by intent
        actions = {
            IntentType.SYMPTOM_INQUIRY: [
                "Schedule a doctor's appointment",
                "Track symptoms in a journal",
                "Note triggers and patterns",
            ],
            IntentType.CONDITION_INFO: [
                "Consult reputable medical websites (CDC, NIH, Mayo Clinic)",
                "Discuss with your healthcare provider",
                "Ask about screening if at risk",
            ],
            IntentType.MEDICATION_INFO: [
                "Consult your pharmacist or prescribing doctor",
                "Review medication guide provided with prescription",
                "Ask about side effects and interactions",
            ],
            IntentType.TREATMENT_INFO: [
                "Discuss options with your healthcare provider",
                "Ask about benefits, risks, and alternatives",
                "Consider a second opinion for major decisions",
            ],
            IntentType.PREVENTION_INFO: [
                "Schedule preventive check-ups",
                "Stay up to date on vaccinations",
                "Follow recommended screening guidelines",
            ],
            IntentType.LIFESTYLE_ADVICE: [
                "Make small, sustainable changes",
                "Consider consulting a registered dietitian",
                "Find enjoyable physical activities",
            ],
            IntentType.APPOINTMENT_GUIDANCE: [
                "Contact your primary care provider",
                "Check if telehealth is available",
                "Prepare questions for your visit",
            ],
            IntentType.GENERAL_HEALTH: [
                "Schedule annual wellness visit",
                "Review family health history",
                "Stay current on preventive care",
            ],
        }

        return actions.get(intent, [
            "Consult a healthcare provider for personalized advice",
            "Use reputable health resources for information",
        ])

    def _get_resources(self, intent: IntentType, risk_level: RiskLevel) -> List[Dict[str, str]]:
        """Get relevant resources."""
        if risk_level in [RiskLevel.HIGH, RiskLevel.EMERGENCY]:
            return self.RESOURCES["emergency"]

        return self.RESOURCES["general"]

    def get_conversation_history(self) -> List[ChatMessage]:
        """Get conversation history."""
        return self.conversation_history

    def clear_history(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []


# Global instance
healthcare_chat_assistant = HealthcareChatAssistant()