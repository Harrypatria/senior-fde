from pathlib import Path
import pandas as pd, numpy as np, json, argparse
BASE=Path(__file__).parent
POLICY=pd.read_csv(BASE/'operating_policy.csv').iloc[0]
def score(path):
    q=pd.read_csv(path); s=pd.read_csv(BASE/'scoring_snapshot.csv'); t=pd.read_csv(BASE/'hidden/scoring_truth.csv')
    required={'transaction_id','rank','amount','fraud_probability','expected_recoverable_loss_myr','review_cost_myr','expected_false_positive_friction_myr','expected_net_value_myr','reason_codes','replay_key'}
    errors=[]; missing=required-set(q.columns)
    if missing: return {'passed':False,'errors':[f'missing columns: {sorted(missing)}']}
    if q.columns.duplicated().any(): return {'passed':False,'errors':['duplicate column names']}
    if len(q)>int(POLICY.review_capacity): errors.append('capacity exceeded')
    if q.transaction_id.isna().any() or q.transaction_id.duplicated().any(): errors.append('missing or duplicate transaction_id')
    if not set(q.transaction_id)<=set(s.transaction_id): errors.append('unknown transaction_id')
    if not q.replay_key.eq('fraud-review:2025-11:'+q.transaction_id.astype(str)).all(): errors.append('invalid replay_key')
    if not q['rank'].eq(np.arange(1,len(q)+1)).all(): errors.append('rank must be consecutive from 1')
    if q.reason_codes.isna().any() or q.reason_codes.astype(str).str.strip().eq('').any(): errors.append('reason_codes must be populated')
    numeric=['amount','fraud_probability','expected_recoverable_loss_myr','review_cost_myr','expected_false_positive_friction_myr','expected_net_value_myr']
    for col in numeric:
        q[col]=pd.to_numeric(q[col],errors='coerce')
        if q[col].isna().any() or not np.isfinite(q[col]).all(): errors.append(f'invalid numeric field: {col}')
    if not q.fraud_probability.between(0,1).all(): errors.append('fraud_probability outside [0,1]')
    if (q[['amount','expected_recoverable_loss_myr','review_cost_myr','expected_false_positive_friction_myr']]<0).any().any(): errors.append('negative monetary value')
    if len(q) and not np.allclose(q.review_cost_myr,float(POLICY.analyst_cost_per_review_myr)): errors.append('review cost inconsistent with policy')
    if len(q) and (q.expected_recoverable_loss_myr > q.amount*float(POLICY.fraud_loss_recovery_rate)+0.02).any(): errors.append('expected recoverable loss exceeds maximum implied by transaction amount and recovery rate')
    expected_friction=(1-q.fraud_probability)*float(POLICY.false_positive_customer_friction_myr)
    if len(q) and not np.allclose(q.expected_false_positive_friction_myr,expected_friction,atol=0.02): errors.append('false-positive friction inconsistent with probability and policy')
    expected_net=q.expected_recoverable_loss_myr-q.review_cost_myr-q.expected_false_positive_friction_myr
    if len(q) and not np.allclose(q.expected_net_value_myr,expected_net,atol=0.02): errors.append('expected_net_value_myr arithmetic inconsistent')
    if len(q) and (q.expected_net_value_myr < -0.02).any(): errors.append('negative expected-net-value cases must not be selected')
    joined=q.merge(s[['transaction_id','amount']],on='transaction_id',how='left',suffixes=('_submitted','_source'))
    if len(q) and not np.allclose(joined.amount_submitted,joined.amount_source,atol=0.01): errors.append('submitted amount does not match scoring snapshot')
    if any(('fraud' in c.lower() and c not in ['fraud_probability']) or c in ['confirmed_fraud','fraud_loss_amount','chargeback_confirmed_at'] for c in q.columns): errors.append('possible outcome leakage in submission')
    if errors: return {'passed':False,'errors':errors}
    merged=q.merge(t,on='transaction_id',how='left',validate='one_to_one')
    if merged.confirmed_fraud.isna().any(): return {'passed':False,'errors':['missing hidden truth join']}
    k=len(q); recovery=float(POLICY.fraud_loss_recovery_rate); review=float(POLICY.analyst_cost_per_review_myr); friction=float(POLICY.false_positive_customer_friction_myr)
    val=float((recovery*merged.fraud_loss_amount*merged.confirmed_fraud).sum()-review*k-friction*(1-merged.confirmed_fraud).sum())
    allx=s.merge(t,on='transaction_id',validate='one_to_one')
    def realised(x): return float((recovery*x.fraud_loss_amount*x.confirmed_fraud).sum()-review*len(x)-friction*(1-x.confirmed_fraud).sum())
    random_values=[realised(allx.sample(n=k,random_state=991+i)) if k else 0.0 for i in range(100)]
    amt=allx.nlargest(k,'amount') if k else allx.iloc[:0]
    fraud_n=int(merged.confirmed_fraud.sum()); fraud_all=int(t.confirmed_fraud.sum()); loss_all=float(t.fraud_loss_amount.sum())
    out={'passed':True,'errors':[],'selected':k,'fraud_cases_selected':fraud_n,'precision_at_selected_k':fraud_n/k if k else 0.0,'fraud_count_recall':fraud_n/fraud_all if fraud_all else 0.0,'fraud_loss_recall':float(merged.fraud_loss_amount.sum()/loss_all) if loss_all else 0.0,'realised_net_value_myr':val,'random_baseline_mean_net_value_myr':float(np.mean(random_values)),'random_baseline_p05_net_value_myr':float(np.quantile(random_values,.05)),'random_baseline_p95_net_value_myr':float(np.quantile(random_values,.95)),'amount_only_baseline_net_value_myr':realised(amt),'value_vs_random_mean_myr':val-float(np.mean(random_values)),'value_vs_amount_only_myr':val-realised(amt),'expected_net_value_claim_myr':float(q.expected_net_value_myr.sum()),'aggregate_expected_minus_realised_myr':float(q.expected_net_value_myr.sum()-val)}
    return out
if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('submission'); a=ap.parse_args(); result=score(a.submission); print(json.dumps(result,indent=2)); raise SystemExit(0 if result['passed'] else 1)
