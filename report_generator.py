"""
Medical Image Report Generator - AI Engine
"""

import os
import json
from typing import Dict, Any
from datetime import datetime

from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage


class MedicalReportGenerator:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found! Check .env file.")
        
        self.vision_model = ChatGroq(
            model="meta-llama/llama-4-scout-17b-16e-instruct",
            api_key=api_key,
            temperature=0.3,
            max_tokens=2048
        )
        
        self.text_model = ChatGroq(
            model="openai/gpt-oss-120b",
            api_key=api_key,
            temperature=0.4,
            max_tokens=2048
        )
    
    def analyze_image(self, image_bytes: bytes, image_type: str, body_part: str) -> Dict[str, Any]:
        """Analyze medical image using AI vision."""
        
        import base64
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        system_prompt = """You are an expert radiologist. Analyze this medical image carefully.
Describe what you see:
- Normal structures
- Any abnormalities
- Potential concerns
Be objective. Only describe, do not diagnose."""

        message = HumanMessage(
            content=[
                {"type": "text", "text": f"This is a {image_type} of the {body_part}. Describe all findings."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_base64}"}}
            ]
        )
        
        response = self.vision_model.invoke([SystemMessage(content=system_prompt), message])
        
        return {
            "description": response.content,
            "image_type": image_type,
            "body_part": body_part,
            "analyzed_at": datetime.now().isoformat()
        }
    
    def extract_findings(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Convert description to structured findings."""
        
        system_prompt = """Extract structured findings from this radiology description.
Return ONLY JSON:
{
    "findings": [{"location": "...", "observation": "...", "significance": "normal/abnormal/concerning"}],
    "abnormalities": ["..."],
    "confidence": "high/medium/low"
}"""

        response = self.text_model.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Description: {analysis['description']}")
        ])
        
        try:
            content = response.content.strip()
            if content.startswith("```json"): content = content[7:]
            if content.startswith("```"): content = content[3:]
            if content.endswith("```"): content = content[:-3]
            content = content.strip()
            findings = json.loads(content)
        except:
            findings = {
                "findings": [{"location": "unknown", "observation": analysis['description'][:200], "significance": "unknown"}],
                "abnormalities": [],
                "confidence": "low"
            }
        
        return findings
    
    def generate_report(self, analysis: Dict[str, Any], findings: Dict[str, Any], 
                       patient_info: Dict[str, str]) -> Dict[str, Any]:
        """Generate professional medical report."""
        
        system_prompt = """You are a board-certified radiologist. Write a professional report:
        
CLINICAL INFORMATION: [patient info]
IMAGING: [type and body part]
FINDINGS: [detailed findings]
IMPRESSION: [diagnostic impression]
RECOMMENDATIONS: [next steps]

Use professional medical terminology. Be clear and concise."""

        user_prompt = f"""
Patient: {patient_info.get('name', 'Unknown')}, Age: {patient_info.get('age', 'Unknown')}, Gender: {patient_info.get('gender', 'Unknown')}
Image: {analysis['image_type']} of {analysis['body_part']}

Findings: {json.dumps(findings, indent=2)}

Write a complete radiology report."""

        response = self.text_model.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        report_text = response.content
        
        critical_terms = ["mass", "tumor", "malignancy", "fracture", "hemorrhage", 
                         "acute", "critical", "severe", "urgent", "cancer"]
        needs_review = any(term in report_text.lower() for term in critical_terms)
        
        return {
            "report_text": report_text,
            "needs_human_review": needs_review,
            "confidence": findings.get("confidence", "medium"),
            "generated_at": datetime.now().isoformat(),
            "status": "pending_review" if needs_review else "ready"
        }
    
    def generate_full_report(self, image_bytes: bytes, image_type: str, 
                            body_part: str, patient_info: Dict[str, str]) -> Dict[str, Any]:
        """Complete pipeline."""
        
        analysis = self.analyze_image(image_bytes, image_type, body_part)
        findings = self.extract_findings(analysis)
        report = self.generate_report(analysis, findings, patient_info)
        
        return {
            "analysis": analysis,
            "findings": findings,
            "report": report,
            "patient_info": patient_info,
            "generated_at": datetime.now().isoformat()
        }


generator = None

def get_generator():
    global generator
    if generator is None:
        generator = MedicalReportGenerator()
    return generator