from fastapi import APIRouter
from pydantic import BaseModel
from app.llm.qwen_client import QwenClient
from app.retrieval.whoogle import WhoogleSearch
from app.retrieval.crawl4ai import crawl_recipe
from app.consensus.scorer import ConsensusEngine
import time

router = APIRouter()
llm = QwenClient()
searcher = WhoogleSearch()
engine = ConsensusEngine(llm)

class QueryRequest(BaseModel):
    user_input: str

@router.post("/query")
async def handle_request(req: QueryRequest):
    start_time = time.time()
    
    # 1. Parse constraints
    print("Step 1: Parsing constraints...")
    constraints = llm.chat(f"JSON only: Extract constraints from {req.user_input}")

    # 2. Web Retrieval - REDUCED TO 2 SOURCES FOR SPEED
    print("Step 2: Searching Whoogle...")
    urls = searcher.search(req.user_input, limit=2) 
    
    # 3. Crawl & Extract
    all_claims = []
    source_domains = []
    for i, url in enumerate(urls):
        print(f"Step 3.{i+1}: Crawling and extracting claims from {url}...")
        content = await crawl_recipe(url)
        # We only take the first 2000 characters to speed up LLM extraction
        claims = engine.extract_atomic_claims(content[:2000]) 
        if claims:
            all_claims.append(claims)
            source_domains.append(url)

    # 4. Consensus
    print("Step 4: Running Consensus Engine...")
    verified_facts = engine.calculate_consensus(all_claims)

    # 5. Synthesis
    print("Step 5: Synthesizing final answer...")
    synth_prompt = f"Using ONLY these facts: {verified_facts}, answer: {req.user_input}"
    final_answer = llm.chat(synth_prompt)

    total_time = time.time() - start_time
    print(f"--- Request Completed in {total_time:.2f} seconds ---")

    return {
        "final_recipe_or_plan": final_answer,
        "agreement_confidence_level": "High" if len(verified_facts) > 3 else "Medium",
        "key_decisions_backed_by_consensus": verified_facts[:5],
        "list_of_source_domains": source_domains
    }