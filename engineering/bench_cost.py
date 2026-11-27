from common import *
from src.agent.agent_graph import _prior_attempts_for_prompt
from src.agent.proposal_generator import ProposalGenerator

def main():
    # Synthetic prices, per million tokens, not provider pricing. No API calls.
    prices={'ASSUMED_input_dollars_per_million':2.0,'ASSUMED_output_dollars_per_million':8.0}
    rows=[]
    for n in [1,10,25,50,100]:
        attempts=[{'params':{'fast_window':i+1,'slow_window':i+21},'sharpe':(i%10)/10,'reasoning':'mock rationale '*10} for i in range(n)]
        for policy in ['recent','folding']:
            state={'all_results':attempts,'attempt_history_policy':policy,'attempt_history_char_budget':6000}
            try:
                hist=_prior_attempts_for_prompt(state); text=ProposalGenerator._format_prior_results(hist); stat=measure(lambda:ProposalGenerator._format_prior_results(_prior_attempts_for_prompt(state)),n=10)
                rows.append({'attempts':n,'policy':policy,'history_chars':len(text),'estimated_history_tokens_4_chars_per_token':len(text)/4,'format_timing':stat})
            except ValueError as e: rows.append({'attempts':n,'policy':policy,'error':str(e)})
    scenarios=[]
    for it in [1,5,20]:
        for inp,out in [(500,100),(4000,800)]:
            dollars=it*(inp*2+out*8)/1e6
            scenarios.append({'iterations':it,'input_tokens_per_call':inp,'output_tokens_per_call':out,'tokens_per_run':it*(inp+out),'dollars_per_run':dollars,'trials_per_run_assuming_5_per_iteration':it*5,'dollars_per_1000_trials':dollars/(it*5)*1000,'dollars_per_accepted_candidate_at_25pct_run_acceptance':dollars/.25,'dollars_per_accepted_candidate_at_100pct_run_acceptance':dollars})
    save('cost',{'assumptions':prices,'description':'one mock LLM call per iteration; 5 evaluated trials per iteration; 4 characters/token is illustrative and not a tokenizer; cost of history is incremental and must not be added if already included in input token counts','attempt_history':rows,'cost_scenarios':scenarios})
if __name__=='__main__':main()
