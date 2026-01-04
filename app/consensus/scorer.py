import json
import re

class ConsensusEngine:
    def __init__(self, llm_client):
        self.llm = llm_client
        # Lowered slightly to allow 2/3 sources to agree (2/3 * 0.9 = 0.6)
        self.threshold = 0.55 

    def extract_atomic_claims(self, text):
        if not text or len(text) < 100:
            return []
        
        # More aggressive prompt to get specific data
        prompt = f"""
        ACT AS A DATA SCRAPER. Extract the exact ingredients and specific cooking steps from the text.
        Format them as a simple list of strings.
        Example: ["1 cup red lentils", "2 tsp turmeric", "Boil for 20 minutes"]
        
        TEXT: {text[:4000]}
        
        RETURN ONLY A JSON LIST. NO INTRO. NO OUTRO.
        """
        raw_response = self.llm.chat(prompt, system="You are a JSON-only extraction bot.")
        
        clean_json = re.sub(r'```json|```', '', raw_response).strip()
        try:
            claims = json.loads(clean_json)
            print(f"DEBUG: Extracted {len(claims)} claims from a source.")
            return claims
        except:
            # Emergency regex if LLM fails JSON
            return re.findall(r'"([^"]*)"', clean_json)

    def calculate_consensus(self, all_source_claims):
        if not all_source_claims: return []
        
        total_sources = len(all_source_claims)
        # Flatten all claims
        flat_claims = [c for sublist in all_source_claims for c in sublist]
        
        verified_facts = []
        print(f"DEBUG: Comparing {len(flat_claims)} total claims across {total_sources} sources...")

        for claim in flat_claims:
            supporting_sources = 0
            # Check how many sources have a similar claim (Keyword matching)
            # We look for key words like "lentil", "paneer", "turmeric"
            keywords = set(re.findall(r'\w+', claim.lower()))
            
            for source_list in all_source_claims:
                source_text = " ".join(source_list).lower()
                # If at least 3 keywords match a line in another source
                match_count = sum(1 for word in keywords if word in source_text and len(word) > 3)
                if match_count >= 2:
                    supporting_sources += 1
            
            # Section 9.2 Formula: score = (supp / total) * credibility
            score = (supporting_sources / total_sources) * 0.9
            
            if score >= self.threshold:
                # Avoid duplicates in verified list
                if not any(claim.lower()[:15] in v.lower() for v in verified_facts):
                    verified_facts.append(claim)
                    
        print(f"DEBUG: Found {len(verified_facts)} verified facts via consensus.")
        return verified_facts