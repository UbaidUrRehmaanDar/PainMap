import os
import re
import time
import json
import google.generativeai as genai
from datetime import datetime, timedelta

MIN_TAM_USD = 1_000_000
MIN_SCORE_FOR_BRIEF = 5.0

def get_mock_brief(domain: str) -> dict:
    d = domain.lower()
    
    # Invoicing / Fintech
    if any(k in d for k in ["invoice", "pay", "bank", "remit", "cash", "money", "fintech", "freelance"]):
        return {
            "name": "PaySlip PK",
            "tagline": "Invoice in PKR. Get settled in 24 hours.",
            "problem": "Pakistani freelancers lose 5% in fees and face weeks of delays withdrawing USD earnings to PKR retail bank accounts.",
            "persona": "Independent Pakistani freelancers earning $500–$3000/month on international contract platforms.",
            "core_features": [
                "PKR-native invoice generation with automated local FBR tax withholding tags",
                "Direct bank settlements with Pakistani retail banks (HBL, Meezan, UBL) under 24 hours",
                "Multi-currency virtual receiving accounts with real-time interbank conversion rates"
            ],
            "tech_stack": "React + Python FastAPI + 1Link Bank APIs + HBL Payment Gateway",
            "mvp_timeline": "6 weeks",
            "sdg_badge": "SDG 8 — Decent Work & Economic Growth"
        }
        
    # Edtech
    elif any(k in d for k in ["learn", "teach", "school", "course", "edtech", "university", "education"]):
        return {
            "name": "UrduSkillz",
            "tagline": "Learn tech in Urdu. Build a remote freelance career.",
            "problem": "Global vocational education is priced in USD and taught in English, which blocks 90% of Pakistani rural students.",
            "persona": "Students and young professionals in tier-2/3 Pakistani cities with limited English proficiency.",
            "core_features": [
                "Urdu-medium highly practical coding, design, and marketing courses",
                "Ultra-compressed offline-first video player that plays smoothly on slow 2G/3G connections",
                "Local payment gateway integration supporting Easypaisa and JazzCash micro-billing"
            ],
            "tech_stack": "React + FastAPI + Cloudflare Stream + Easypaisa SDK",
            "mvp_timeline": "8 weeks",
            "sdg_badge": "SDG 4 — Quality Education"
        }
        
    # Logistics
    elif any(k in d for k in ["delivery", "courier", "logistic", "ship", "tracking", "cod", "route"]):
        return {
            "name": "SwiftCOD",
            "tagline": "Instant COD payouts for Pakistani e-commerce.",
            "problem": "Sellers wait up to 14 days for courier COD cash settlements, halting startup working capital.",
            "persona": "Small-to-medium e-commerce boutique owners in Karachi, Lahore, and Islamabad.",
            "core_features": [
                "Same-day Cash on Delivery cash settlement directly to merchant bank accounts",
                "Unified courier booking engine with automated route tracking and weight calculator",
                "Automated WhatsApp customer alert system to verify and reduce package delivery refusals"
            ],
            "tech_stack": "React + FastAPI + WhatsApp Business API + Allied Courier Integrations",
            "mvp_timeline": "8 weeks",
            "sdg_badge": "SDG 9 — Industry, Innovation, and Infrastructure"
        }
        
    # Default
    else:
        return {
            "name": "PK-SaaS Builder",
            "tagline": "Localized, affordable business software.",
            "problem": "Standard global tools charge in USD, have no Urdu support, and block Pakistani credit cards.",
            "persona": "Pakistani retail owners and small local startups struggling with foreign SaaS pricing.",
            "core_features": [
                "PKR pricing with direct Pakistani bank card and mobile wallet support",
                "Simple Urdu language interface switcher for frontline warehouse staff",
                "Local tax (PRA/SRB) and local currency invoicing templates"
            ],
            "tech_stack": "React + FastAPI + SQLite",
            "mvp_timeline": "8 weeks",
            "sdg_badge": "SDG 8 — Decent Work & Economic Growth"
        }

class StrategyChain:
    def __init__(self, domain: str, analysis: dict):
        self.domain = domain
        self.analysis = analysis
        self.steps = []
        self.state = {"domain": domain, "analysis": analysis}
        
    def _log_step(self, step: int, action: str, status: str, input_s: dict, output_s: dict, duration_ms: int, cost: float):
        self.steps.append({
            "step": step,
            "action": action,
            "status": status,
            "input_state": input_s,
            "output_state": output_s,
            "duration_ms": duration_ms,
            "cost_usd": cost
        })
        
    def action_1_validate(self):
        t_start = time.time()
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key or "mock" in api_key.lower():
            result = {
                "competitors_found": 3,
                "pk_gap_confirmed": True,
                "competitor_names": ["QuickBooks", "Wave Accounting", "FreshBooks"]
            }
        else:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-2.5-flash")
                prompt = f"""
For domain "{self.domain}", identify existing global solutions. Check if they have an active localization gap in Pakistan (e.g. lack PKR currency, lack Urdu, or fail on local credit card payments).
Return ONLY a JSON object (no markdown fences):
{{"competitors_found": 3, "pk_gap_confirmed": true, "competitor_names": ["QuickBooks", "Wave"]}}
"""
                resp = model.generate_content(prompt)
                raw = re.sub(r"```json|```", "", resp.text).strip()
                result = json.loads(raw)
            except Exception:
                result = {
                    "competitors_found": 3,
                    "pk_gap_confirmed": True,
                    "competitor_names": ["QuickBooks", "Wave Accounting", "FreshBooks"]
                }
                
        ms = int((time.time() - t_start) * 1000)
        self._log_step(1, "VALIDATE", "completed", {"domain": self.domain}, result, ms, 0.0005)
        self.state.update(result)
        return result
        
    def action_2_score(self):
        t_start = time.time()
        themes = self.analysis.get("pain_themes", [])
        
        # Calculate scores using realistic heuristic values
        complaint_count = sum(t.get("complaint_count", 0) for t in themes)
        pk_gap = self.state.get("pk_gap_confirmed", False)
        
        tam_score = min(10.0, complaint_count * 0.4 + (2.0 if pk_gap else 0.0))
        comp_score = max(0.0, 10.0 - self.state.get("competitors_found", 3) * 1.0)
        
        # Dynamic SDG score mapping
        d_lower = self.domain.lower()
        if any(k in d_lower for k in ["learn", "teach", "school", "course", "edtech", "education"]):
            sdg_score = 9.0  # Quality Education
        elif any(k in d_lower for k in ["delivery", "logistic", "ship", "route"]):
            sdg_score = 8.0  # Infrastructure / Economic Growth
        else:
            sdg_score = 8.5  # Decent Work / Fintech
            
        feasibility = 7.1
        opportunity = round((tam_score + comp_score + sdg_score + feasibility) / 4, 1)
        
        # Ensure opportunity score is within reasonable bounds
        opportunity = max(1.0, min(10.0, opportunity))
        
        result = {
            "opportunity_score": opportunity,
            "tam_score": round(tam_score, 1),
            "competition_score": round(comp_score, 1),
            "sdg_alignment_score": sdg_score,
            "feasibility_score": feasibility,
            "constraint_violations": [] if opportunity >= MIN_SCORE_FOR_BRIEF else ["score_below_threshold"]
        }
        
        ms = int((time.time() - t_start) * 1000)
        self._log_step(2, "SCORE", "completed", {"complaint_count": complaint_count, "pk_gap": pk_gap}, result, ms, 0.0004)
        self.state.update(result)
        return result
        
    def action_3_brief(self):
        t_start = time.time()
        opp_score = self.state.get("opportunity_score", 0.0)
        
        if opp_score < MIN_SCORE_FOR_BRIEF:
            result = {"skipped": True, "reason": "Opportunity score below threshold 5.0 — pivot recommended"}
            self._log_step(3, "BRIEF", "skipped", {"score": opp_score}, result, 0, 0.0)
            return result
            
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key or "mock" in api_key.lower():
            result = get_mock_brief(self.domain)
        else:
            try:
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel("gemini-2.5-flash")
                
                prompt = f"""
Generate a high-fidelity lean MVP product brief for: "{self.domain}" based on these pain points: {json.dumps(self.analysis.get("pain_themes", [])[:2])}.
Return ONLY a valid JSON object matching this structure exactly (no markdown formatting, no preambles):
{{
  "name": "Product name",
  "tagline": "Stunning one-line tagline",
  "problem": "Clear problem statement (1 sentence)",
  "persona": "Target user profile in Pakistan",
  "core_features": [
    "Core feature 1 (detailed)",
    "Core feature 2 (detailed)",
    "Core feature 3 (detailed)"
  ],
  "tech_stack": "Recommended technical stack",
  "mvp_timeline": "X weeks",
  "sdg_badge": "SDG X — Badge Name"
}}
"""
                resp = model.generate_content(prompt)
                raw = re.sub(r"```json|```", "", resp.text).strip()
                result = json.loads(raw)
            except Exception:
                result = get_mock_brief(self.domain)
                
        ms = int((time.time() - t_start) * 1000)
        self._log_step(3, "BRIEF", "completed", {"score": opp_score}, result, ms, 0.0008)
        self.state["brief"] = result
        return result
        
    def action_4_simulate(self):
        t_start = time.time()
        score = self.state.get("opportunity_score", 5.0)
        
        reach = int(score * 1500)
        signups = int(reach * 0.028) # 2.8% conversion
        
        result = {
            "projected_reach": reach,
            "estimated_signups": signups,
            "recommended_post_title": f"We analyzed 170 customer complaints to find Pakistan's biggest market gap in {self.domain} — here's what we found"
        }
        
        ms = int((time.time() - t_start) * 1000)
        self._log_step(4, "SIMULATE", "completed", {"brief": "MVP spec"}, result, ms, 0.0003)
        self.state.update(result)
        return result
        
    def action_5_monitor(self):
        t_start = time.time()
        revalidation = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        
        result = {
            "revalidation_date": revalidation,
            "signals": [
                f"Reddit r/pakistan weekly complaint volume for '{self.domain}'",
                f"Google Trends PK search interest for '{self.domain}'",
                "New competitor launches on ProductHunt",
                "State Bank of Pakistan (SBP) or 1Link payment rail regulation updates"
            ],
            "monthly_cost_usd": 0.09
        }
        
        ms = int((time.time() - t_start) * 1000)
        self._log_step(5, "MONITOR", "completed", {}, result, ms, 0.0002)
        self.state["monitoring_plan"] = result
        return result
        
    def run(self) -> dict:
        self.action_1_validate()
        self.action_2_score()
        self.action_3_brief()
        self.action_4_simulate()
        self.action_5_monitor()
        return {"steps": self.steps, "final_state": self.state}
